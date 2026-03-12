from abc import ABC, abstractmethod
from datetime import datetime

# --- INÍCIO DA CORREÇÃO DE COMPATIBILIDADE ---
# O bloco abaixo garante que o código funcione tanto se 'notifications' for visto como raiz
# quanto se estiver dentro de '_Modulo_natureza' (seu caso atual no Airflow).
try:
    # Tenta o import original (mantém compatibilidade com outros robôs)
    from notifications.services import send_message, gmail_authenticate
except ImportError:
    # Se falhar, tenta o import relativo/absoluto correto para a estrutura atual
    try:
        from .services import send_message, gmail_authenticate
    except ImportError:
        from _Modulo_natureza.notifications.services import send_message, gmail_authenticate
# --- FIM DA CORREÇÃO ---

# Nota: Mantive o utils como estava, assumindo que ele não deu erro. 
# Se der erro no 'utils', aplique a mesma lógica de try/except acima.
from utils.logger import logger 

class INotification(ABC):
    """
    Interface abstrata para serviços de notificação.

    Define o contrato obrigatório para implementações de notificação:
        - Envio de notificações genéricas
        - Envio de notificações de resumo estruturadas

    Métodos:
        send_notification: Envio básico de mensagem
        send_summary_notification: Envio de relatório estruturado
        _get_current_datetime: Utilitário para timestamp formatado
    """

    @abstractmethod
    def send_notification(self, destinatarios: str, assunto: str, conteudo: str) -> bool:
        """
        Envia notificação para um ou mais destinatários.

        Args:
            destinatarios: String com emails separados por vírgula
            assunto: Linha de assunto da mensagem
            conteudo: Corpo da mensagem (texto/HTML)

        Returns:
            bool: True se enviado com sucesso, False caso contrário
        """
        pass

    @abstractmethod
    def send_summary_notification(self, destinatarios: str, dados_resumo: dict) -> bool:
        """
        Gera e envia notificação de resumo a partir de dados estruturados.

        Args:
            destinatarios str: String com emails separados por vírgula
            dados_resumo dict: Dicionário com estrutura específica:
                 ```python
                 {
                     'total_tasks': int,          # Total de tarefas executadas
                     'successful_tasks': int,      # Tarefas concluídas com sucesso
                     'total_records': int,         # Registros processados no total
                     'date_range': Tuple[Date],    # Período de dados (opcional)
                     'results': Dict[str, dict]    # Detalhes por tarefa
                 }
                 ```

                 Estrutura do 'results':
                 ```python
                 {
                     'task_name': {
                         'status': 'success'|'error',  # Resultado da execução
                         'count': int,                 # Registros processados
                         'error': str                  # Mensagem de erro (se aplicável)
                     }
                 }
                 ```

        Returns:
            bool: Resultado da operação de envio
        """
        pass

    def _get_current_datetime(self) -> str:
        """
        Retorna timestamp atual formatado.

        Formato: DD/MM/AAAA HH:MM:SS (ex: 15/07/2023 14:30:45)

        Returns:
            str: Data/hora formatada
        """
        return datetime.now().strftime('%d/%m/%Y %H:%M:%S')

class EmailNotificationInterface(INotification):
    """
    Implementação de notificação via API Gmail.

    Características:
        - Autenticação automática com serviço Gmail
        - Formatação de relatórios estruturados
        - Logging detalhado de operações

    Herda:
        INotification: Implementa interface de notificação
    """

    def __init__(self):
        """Inicializa com serviço Gmail autenticado e logger."""
        self.logger = logger
        self.gmail_service = gmail_authenticate()  # Autenticação ao instanciar

    def send_notification(self, destinatarios: str, assunto: str, conteudo: str) -> bool:
        """
        Envio de notificação genérica por email.

        Fluxo:
            1. Log de início de operação
            2. Chamada ao serviço de envio
            3. Log de resultado
            4. Retorno booleano

        Args:
            destinatarios: Endereços de email dos destinatários
            assunto: Assunto do email
            conteudo: Conteúdo da mensagem

        Returns:
            bool: Status de sucesso do envio (True para sucesso, False para falha)

        Raises:
            Exception: Qualquer exceção que ocorra durante o envio será capturada
                      e resultará em retorno False (não propagada)
        """
        try:
            self.logger.info(f"Enviando notificação para: {destinatarios}")
            send_message(self.gmail_service, destinatarios, assunto, conteudo)
            self.logger.info("Notificação enviada com sucesso")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao enviar notificação: {str(e)}")
            return False

    def send_summary_notification(self, destinatarios: str, dados_resumo: dict) -> bool:
        """
        Gera e envia relatório de execução formatado.

        Estrutura do relatório:
            - Cabeçalho com metadados de execução
            - Seção de período de dados (se aplicável)
            - Detalhamento por tarefa com status
            - Mensagens de erro (para tarefas falhas)

        O assunto é fixo: "Resumo - VALIDAÇÃO AUTOMÁTICA"

        Args:
            destinatarios: String com emails separados por vírgula
            dados_resumo: Dicionário estruturado conforme INotification

        Returns:
            bool: Resultado do envio via send_notification()
        """
        assunto = "Resumo - VALIDAÇÃO AUTOMÁTICA"

        # Construção do relatório formatado
        conteudo = f"""
Resumo da Ingestão Automática
{"="*50}

Data/Hora: {self._get_current_datetime()}
Tarefas Completadas com Sucesso: {dados_resumo.get('successful_tasks', 0)} / {dados_resumo.get('total_tasks', 0)}
Total de Registros Processados: {dados_resumo.get('total_records', 0)}
"""

        # Adiciona período de dados se existir
        date_range = dados_resumo.get('date_range')
        if date_range:
            # Converte datas para string (suporta tuplas ou objetos únicos)
            date_strings = [str(date) for date in date_range]
            date_str = ", ".join(date_strings) if len(date_strings) > 1 else date_strings[0]
            conteudo += f"Período de Dados: {date_str}\n"

        # Seção detalhada por tarefa
        conteudo += "\nDetalhes por Tarefa:\n"
        conteudo += "-" * 50 + "\n"

        results = dados_resumo.get('results', {})
        for task_name, result in results.items():
            # Ícones visuais para status
            status = "✅ SUCESSO" if result.get('status') == 'success' else "❌ ERRO"
            conteudo += f"\nTarefa: {task_name}\n"
            conteudo += f"Status: {status}\n"
            conteudo += f"Registros Processados: {result.get('count', 0)}\n"

            # Detalhes de erro para falhas
            if result.get('status') != 'success':
                conteudo += f"Detalhes do Erro: {result.get('error', 'Erro desconhecido')}\n"

        # Rodapé do relatório
        conteudo += "\n" + "=" * 50 + "\n"
        conteudo += "Sistema de Ingestão Automática"

        return self.send_notification(destinatarios, assunto, conteudo)

class ConsoleNotificationInterface(INotification):
    """
    Implementação de notificação para console (modo de desenvolvimento).

    Características:
        - Simula envio de notificações imprimindo no console
        - Não requer autenticação externa
        - Útil para testes e ambientes de desenvolvimento

    Herda:
        INotification: Implementa interface de notificação
    """

    def send_notification(self, destinatarios: str, assunto: str, conteudo: str) -> bool:
        """
        Simula envio imprimindo notificação no console.

        Formato:
            Linha divisória
            Cabeçalho com assunto e destinatários
            Corpo da mensagem
            Linha divisória

        Returns:
            bool: Sempre retorna True (simulação bem-sucedida)
        """
        print(f"\n{'='*50}\nNotificação: {assunto}\nPara: {destinatarios}\n{conteudo}\n{'='*50}")
        return True

    def send_summary_notification(self, destinatarios: str, dados_resumo: dict) -> bool:
        """
        Simula envio de resumo com versão simplificada.

        Args:
            destinatarios: String com emails (não utilizado na saída)
            dados_resumo: Dicionário com dados de resumo

        Returns:
            bool: Sempre True
        """
        assunto = "Resumo de Validação"
        conteudo = f"Validação concluída com {dados_resumo.get('successful_tasks', 0)} sucessos"
        return self.send_notification(destinatarios, assunto, conteudo)
    