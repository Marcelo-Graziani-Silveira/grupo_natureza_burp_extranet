import os
import pickle
from base64 import urlsafe_b64encode
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from email.mime.audio import MIMEAudio
from email.mime.base import MIMEBase
from mimetypes import guess_type as guess_mime_type
from googleapiclient.discovery import build, Resource
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from utils.path import get_credentials_path, get_creds_from_json
from typing import Optional, List, Dict, Any

# Escopos necessários para autenticação Gmail API
SCOPES = [
    'https://mail.google.com/',
    'https://www.googleapis.com/auth/gmail.send'
]

# Email do remetente carregado das credenciais
SENDER_EMAIL = get_creds_from_json('gmail_creds.json')['email']

def gmail_authenticate() -> Resource:
    """
    Realiza autenticação OAuth2 com a API Gmail.

    Fluxo de autenticação:
        1. Tenta carregar credenciais de um token.pickle existente
        2. Se inválido ou expirado, renova com refresh token
        3. Se não disponível, inicia fluxo de autenticação interativa
        4. Salva as novas credenciais em token.pickle

    Returns:
        googleapiclient.discovery.Resource: Serviço Gmail autenticado

    Gera:
        FileNotFoundError: Se gmail_creds.json não existir
        google.auth.exceptions.RefreshError: Se refresh token falhar
    """
    creds = None
    token_path = get_credentials_path() / 'token.pickle'

    # Tenta carregar token existente
    if token_path.exists():
        with open(token_path, "rb") as token:
            creds = pickle.load(token)

    # Renova ou inicia novo fluxo de autenticação
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            credentials_path = get_credentials_path() / 'gmail_creds.json'
            flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
            creds = flow.run_local_server(port=0)

        # Salva as credenciais renovadas
        with open(token_path, "wb") as token:
            pickle.dump(creds, token)

    return build('gmail', 'v1', credentials=creds)

def add_attachment(message: MIMEMultipart, filename: str) -> None:
    """
    Adiciona um anexo a uma mensagem MIME multipart.

    Detecta automaticamente o tipo MIME do arquivo e cria a parte
    correspondente (texto, imagem, áudio ou binário genérico).

    Args:
        message: Objeto MIMEMultipart pai
        filename: Caminho completo do arquivo a ser anexado

    Raises:
        FileNotFoundError: Se o arquivo não existir
        IOError: Em falhas de leitura do arquivo
    """
    content_type, encoding = guess_mime_type(filename)
    if not content_type or encoding:
        content_type = 'application/octet-stream'  # Tipo padrão para binários

    main_type, sub_type = content_type.split('/', 1)

    with open(filename, 'rb') as f:
        file_data = f.read()

    # Cria parte MIME adequada ao tipo de conteúdo
    if main_type == 'text':
        msg = MIMEText(file_data.decode('utf-8'), _subtype=sub_type)
    elif main_type == 'image':
        msg = MIMEImage(file_data, _subtype=sub_type)
    elif main_type == 'audio':
        msg = MIMEAudio(file_data, _subtype=sub_type)
    else:
        msg = MIMEBase(main_type, sub_type)
        msg.set_payload(file_data)

    # Configura cabeçalhos do anexo
    filename = os.path.basename(filename)
    msg.add_header('Content-Disposition', 'attachment', filename=filename)
    message.attach(msg)

def build_message(destination: str, subject: str, body: str, attachments: Optional[List[str]] = None) -> Dict[str, str]:
    """
    Constrói mensagem MIME pronta para envio pela API Gmail.

    Args:
        destination: Email do destinatário
        subject: Assunto da mensagem
        body: Corpo da mensagem (texto/HTML)
        attachments: Lista opcional de caminhos de arquivos para anexar

    Returns:
        Mensagem no formato
            ```python
            {'raw': base64_encoded_message}
            ```

    Comportamento:
        - Sem anexos: cria mensagem simples (MIMEText)
        - Com anexos: cria container multipart (MIMEMultipart)
    """
    attachments = attachments or []

    if not attachments:
        message = MIMEText(body)  # Mensagem simples
    else:
        message = MIMEMultipart()  # Container para partes múltiplas
        message.attach(MIMEText(body))  # Adiciona corpo como primeira parte
        for file in attachments:
            add_attachment(message, file)  # Adiciona cada anexo

    # Configura cabeçalhos essenciais
    message['to'] = destination
    message['from'] = SENDER_EMAIL
    message['subject'] = subject

    # Codifica em Base64 seguro para URLs
    return {'raw': urlsafe_b64encode(message.as_bytes()).decode()}

def send_message(service: Any, destination: str, subject: str, body: str, attachments: Optional[List[str]] = None) -> Dict[str, Any]:
    """
    Envia email através da API Gmail.

    Args:
        service: Serviço Gmail autenticado
        destination: Email do destinatário
        subject: Assunto da mensagem
        body: Corpo da mensagem
        attachments: Lista opcional de caminhos de arquivos

    Returns:
        dict: Resposta da API Gmail com detalhes da mensagem enviada

    Raises:
        googleapiclient.errors.HttpError: Em falhas de comunicação com a API
    """
    return service.users().messages().send(
        userId="me",  # 'me' refere-se ao usuário autenticado
        body=build_message(destination, subject, body, attachments)
    ).execute()
