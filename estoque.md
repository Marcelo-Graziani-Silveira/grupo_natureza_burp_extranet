# Criar relatório estoque

```
REQUEST

POST /orders-bff/api/export/STOCK HTTP/2
Host: mar-api-gateway-front.demanda-abastecimento.grupoboticario.digital
Content-Length: 298
Sec-Ch-Ua-Platform: "Windows"
Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMjI1NDYsIm5iZiI6MTc1MzExODk0Niwic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzExODk0Nn0.VxG9Z0l7NVm3I-OrhnJYwkS5ih6ukMsbn8n_iUIbqkyvxWMyazlBrbeXrtNMiVwHVO5XtqnPsaAFNBAwlHmNhYvkza4wVBS0YbtAAi3POxPmdUkv9YVMOiCe6PHcCheGv4WbtgoeS_ROFSTc9ecjWUyTifeDBPtAcwqw-apm6x56xAY3X7Y5bU8-1fSKr43jIgjx2pTGGfnaGFAdO3aTqXYVzkWU8-5FghICDBrkNneroVPEuSEyereOS7ov_camYc3wtK_JstrkvrlwrnqlrsvbkrC2hfjl3Ox6M2d6VKvovL-Sfb0FDsncEfZHEjaUHu9iB54XEgPvqcEaduhznQ
X-User-Id: 192746
X-Correlation-Id: 74948bf5-e3ce-46aa-b86d-ac6eb5ab1f33
Sec-Ch-Ua: "Not:A-Brand";v="24", "Chromium";v="134"
X-Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMjI1NDYsIm5iZiI6MTc1MzExODk0Niwic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzExODk0Nn0.VxG9Z0l7NVm3I-OrhnJYwkS5ih6ukMsbn8n_iUIbqkyvxWMyazlBrbeXrtNMiVwHVO5XtqnPsaAFNBAwlHmNhYvkza4wVBS0YbtAAi3POxPmdUkv9YVMOiCe6PHcCheGv4WbtgoeS_ROFSTc9ecjWUyTifeDBPtAcwqw-apm6x56xAY3X7Y5bU8-1fSKr43jIgjx2pTGGfnaGFAdO3aTqXYVzkWU8-5FghICDBrkNneroVPEuSEyereOS7ov_camYc3wtK_JstrkvrlwrnqlrsvbkrC2hfjl3Ox6M2d6VKvovL-Sfb0FDsncEfZHEjaUHu9iB54XEgPvqcEaduhznQ
Sec-Ch-Ua-Mobile: ?0
X-Username: lucas.neris
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36
Accept: */*
Content-Type: application/json
Origin: https://extranet.grupoboticario.com.br
Sec-Fetch-Site: cross-site
Sec-Fetch-Mode: cors
Sec-Fetch-Dest: empty
Referer: https://extranet.grupoboticario.com.br/
Accept-Encoding: gzip, deflate, br
Accept-Language: en-US,en;q=0.9,pt;q=0.8
Priority: u=1, i

{"storeCodes":["23259"],"cpId":10145,"fileType":"CSV","userId":"192746","metadata":{"storeCodes":["23259"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 23259.CSV","create_at":"2025-07-21T17:34:17.445Z","exportType":"STOCK"},"validateOnRequest":true}
```

```
RESPONSE

HTTP/2 201 Created
Date: Mon, 21 Jul 2025 17:34:17 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 52
Apigw-Requestid: OEgEFg11IAMESPA=
Content-Security-Policy: default-src 'self';base-uri 'self';font-src 'self' https: data:;form-action 'self';frame-ancestors 'self';img-src 'self' data:;object-src 'none';script-src 'self';script-src-attr 'none';style-src 'self' https: 'unsafe-inline';upgrade-insecure-requests
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Resource-Policy: same-origin
Origin-Agent-Cluster: ?1
Referrer-Policy: no-referrer
Strict-Transport-Security: max-age=15552000; includeSubDomains
X-Content-Type-Options: nosniff
X-Dns-Prefetch-Control: off
X-Download-Options: noopen
X-Frame-Options: SAMEORIGIN
X-Permitted-Cross-Domain-Policies: none
X-Xss-Protection: 0
Vary: Origin
Access-Control-Allow-Origin: https://extranet.grupoboticario.com.br
Access-Control-Allow-Credentials: true
Access-Control-Expose-Headers: authorization,correlationid,user,userid,x-application-error,x-authorization,x-correlation-id,x-user-id,x-username

{"id":"687e7a190a1e1e49ec4e99a9","status":"CREATED"}
```

# Verificar o status do relatório

```
REQUEST

GET /orders-bff/api/export/STOCK/sidebar?userId=192746 HTTP/2
Host: mar-api-gateway-front.demanda-abastecimento.grupoboticario.digital
Sec-Ch-Ua-Platform: "Windows"
Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMjI1NDYsIm5iZiI6MTc1MzExODk0Niwic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzExODk0Nn0.VxG9Z0l7NVm3I-OrhnJYwkS5ih6ukMsbn8n_iUIbqkyvxWMyazlBrbeXrtNMiVwHVO5XtqnPsaAFNBAwlHmNhYvkza4wVBS0YbtAAi3POxPmdUkv9YVMOiCe6PHcCheGv4WbtgoeS_ROFSTc9ecjWUyTifeDBPtAcwqw-apm6x56xAY3X7Y5bU8-1fSKr43jIgjx2pTGGfnaGFAdO3aTqXYVzkWU8-5FghICDBrkNneroVPEuSEyereOS7ov_camYc3wtK_JstrkvrlwrnqlrsvbkrC2hfjl3Ox6M2d6VKvovL-Sfb0FDsncEfZHEjaUHu9iB54XEgPvqcEaduhznQ
X-User-Id: 192746
X-Correlation-Id: e248888c-c3dd-4307-aaa9-1859fd9de9d0
Sec-Ch-Ua: "Not:A-Brand";v="24", "Chromium";v="134"
X-Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMjI1NDYsIm5iZiI6MTc1MzExODk0Niwic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzExODk0Nn0.VxG9Z0l7NVm3I-OrhnJYwkS5ih6ukMsbn8n_iUIbqkyvxWMyazlBrbeXrtNMiVwHVO5XtqnPsaAFNBAwlHmNhYvkza4wVBS0YbtAAi3POxPmdUkv9YVMOiCe6PHcCheGv4WbtgoeS_ROFSTc9ecjWUyTifeDBPtAcwqw-apm6x56xAY3X7Y5bU8-1fSKr43jIgjx2pTGGfnaGFAdO3aTqXYVzkWU8-5FghICDBrkNneroVPEuSEyereOS7ov_camYc3wtK_JstrkvrlwrnqlrsvbkrC2hfjl3Ox6M2d6VKvovL-Sfb0FDsncEfZHEjaUHu9iB54XEgPvqcEaduhznQ
Sec-Ch-Ua-Mobile: ?0
X-Username: lucas.neris
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36
Accept: */*
Content-Type: application/json
Origin: https://extranet.grupoboticario.com.br
Sec-Fetch-Site: cross-site
Sec-Fetch-Mode: cors
Sec-Fetch-Dest: empty
Referer: https://extranet.grupoboticario.com.br/
Accept-Encoding: gzip, deflate, br
Accept-Language: en-US,en;q=0.9,pt;q=0.8
Priority: u=1, i
```

```bash
RESPONSE

HTTP/2 200 OK
Date: Mon, 21 Jul 2025 17:34:21 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 5653
Apigw-Requestid: OEgErgPioAMESKQ=
Content-Security-Policy: default-src 'self';base-uri 'self';font-src 'self' https: data:;form-action 'self';frame-ancestors 'self';img-src 'self' data:;object-src 'none';script-src 'self';script-src-attr 'none';style-src 'self' https: 'unsafe-inline';upgrade-insecure-requests
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Resource-Policy: same-origin
Origin-Agent-Cluster: ?1
Referrer-Policy: no-referrer
Strict-Transport-Security: max-age=15552000; includeSubDomains
X-Content-Type-Options: nosniff
X-Dns-Prefetch-Control: off
X-Download-Options: noopen
X-Frame-Options: SAMEORIGIN
X-Permitted-Cross-Domain-Policies: none
X-Xss-Protection: 0
Vary: Origin
Access-Control-Allow-Origin: https://extranet.grupoboticario.com.br
Access-Control-Allow-Credentials: true
Access-Control-Expose-Headers: authorization,correlationid,user,userid,x-application-error,x-authorization,x-correlation-id,x-user-id,x-username

{"items":[{"requestId":"687e7a190a1e1e49ec4e99a9","status":"SUCCESS","message":null,"viewed":false,"downloadCount":0,"fileName":"CONSULTA_DE_ESTOQUE_[23259]_20250721143417.zip","metadata":{"storeCodes":["23259"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 23259.CSV","create_at":"2025-07-21 14:34:17","exportType":"STOCK","updated_at":"2025-07-21 14:34:19"}},{"requestId":"687e7940eae5907f1741ec7c","status":"SUCCESS","message":null,"viewed":true,"downloadCount":0,"fileName":"CONSULTA_DE_ESTOQUE_[23259]_20250721143040.zip","metadata":{"storeCodes":["23259"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 23259.CSV","create_at":"2025-07-21 14:30:40","exportType":"STOCK","updated_at":"2025-07-21 14:34:15"}},{"requestId":"687e7930eae5907f1741ec79","status":"SUCCESS","message":null,"viewed":true,"downloadCount":0,"fileName":"CONSULTA_DE_ESTOQUE_[23259]_20250721143024.xlsx","metadata":{"storeCodes":["23259"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 23259.XLSX","create_at":"2025-07-21 14:30:24","exportType":"STOCK","updated_at":"2025-07-21 14:30:34"}},{"requestId":"687e750f0a1e1e49ec4e996a","status":"SUCCESS","message":null,"viewed":true,"downloadCount":1,"fileName":"CONSULTA_DE_ESTOQUE_[5668]_20250721141247.zip","metadata":{"storeCodes":["5668"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 5668.CSV","create_at":"2025-07-21 14:12:47","exportType":"STOCK","updated_at":"2025-07-21 14:22:15"}},{"requestId":"687e584eeae5907f1741eb99","status":"SUCCESS","message":null,"viewed":true,"downloadCount":0,"fileName":"CONSULTA_DE_ESTOQUE_[13401]_20250721121006.xlsx","metadata":{"storeCodes":["13401"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 13401.XLSX","create_at":"2025-07-21 12:10:06","exportType":"STOCK","updated_at":"2025-07-21 14:22:11"}},{"requestId":"687e556f0a1e1e49ec4e98a4","status":"SUCCESS","message":null,"viewed":true,"downloadCount":0,"fileName":"CONSULTA_DE_ESTOQUE_[23259]_20250721115751.xlsx","metadata":{"storeCodes":["23259"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 23259.XLSX","create_at":"2025-07-21 11:57:51","exportType":"STOCK","updated_at":"2025-07-21 12:01:51"}},{"requestId":"687e471e8b3f5f1eacc7f05c","status":"SUCCESS","message":null,"viewed":true,"downloadCount":1,"fileName":"CONSULTA_DE_ESTOQUE_[23259-910235]_20250721105646.zip","metadata":{"storeCodes":["23259","910030","22241","22455","13050","5668","13045","22013","22001","22012","21002","22011","17318","14618","13401","35779","13837","13841","35777","14226","35780","900858","35774","35775","35776","20040","20041","8033","7731","8032","4335","4336","4338","4339","5959","7444","6058","12425","12446","12529","12535","12762","12763","12921","910235"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 23259-910235.CSV","create_at":"2025-07-21 10:56:46","exportType":"STOCK","updated_at":"2025-07-21 11:59:44"}},{"requestId":"687e444f8b3f5f1eacc7eed7","status":"SUCCESS","message":null,"viewed":true,"downloadCount":0,"fileName":"CONSULTA_DE_ESTOQUE_[22242-21344]_20250721104447.xlsx","metadata":{"storeCodes":["22242","23092","22628","22015","22014","13765","21825","18870","20022","21302","21344"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 22242-21344.XLSX","create_at":"2025-07-21 10:44:47","exportType":"STOCK","updated_at":"2025-07-21 10:59:07"}},{"requestId":"687e43edcf52e51aa400b248","status":"SUCCESS","message":null,"viewed":true,"downloadCount":0,"fileName":"CONSULTA_DE_ESTOQUE_[23259-910235]_20250721104309.zip","metadata":{"storeCodes":["23259","910030","22241","22455","13050","5668","13045","22013","22001","22012","21002","22011","17318","14618","13401","35779","13837","13841","35777","14226","35780","900858","35774","35775","35776","20040","20041","8033","7731","8032","4335","4336","4338","4339","5959","7444","6058","12425","12446","12529","12535","12762","12763","12921","910235"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 23259-910235.CSV","create_at":"2025-07-21 10:43:09","exportType":"STOCK","updated_at":"2025-07-21 10:45:41"}},{"requestId":"687e432acf52e51aa400b216","status":"SUCCESS","message":null,"viewed":true,"downloadCount":0,"fileName":"CONSULTA_DE_ESTOQUE_[22242-21344]_20250721103954.zip","metadata":{"storeCodes":["22242","23092","22628","22015","22014","13765","21825","18870","20022","21302","21344"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 22242-21344.CSV","create_at":"2025-07-21 10:39:54","exportType":"STOCK","updated_at":"2025-07-21 10:44:55"}},{"requestId":"687e40cecf52e51aa400b131","status":"SUCCESS","message":null,"viewed":true,"downloadCount":1,"fileName":"CONSULTA_DE_ESTOQUE_[23259-910235]_20250721102950.zip","metadata":{"storeCodes":["23259","910030","22241","22455","13050","5668","13045","22013","22001","22012","21002","22011","17318","14618","13401","35779","13837","13841","35777","14226","35780","900858","35774","35775","35776","20040","20041","8033","7731","8032","4335","4336","4338","4339","5959","7444","6058","12425","12446","12529","12535","12762","12763","12921","910235"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 23259-910235.CSV","create_at":"2025-07-21 10:29:50","exportType":"STOCK","updated_at":"2025-07-21 10:32:36"}}]}
```

# Obter URL de download

```
REQUEST

GET /orders-bff/api/export/687e7940eae5907f1741ec7c/download?redirect=false HTTP/2
Host: mar-api-gateway-front.demanda-abastecimento.grupoboticario.digital
Sec-Ch-Ua-Platform: "Windows"
Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMjI1NDYsIm5iZiI6MTc1MzExODk0Niwic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzExODk0Nn0.VxG9Z0l7NVm3I-OrhnJYwkS5ih6ukMsbn8n_iUIbqkyvxWMyazlBrbeXrtNMiVwHVO5XtqnPsaAFNBAwlHmNhYvkza4wVBS0YbtAAi3POxPmdUkv9YVMOiCe6PHcCheGv4WbtgoeS_ROFSTc9ecjWUyTifeDBPtAcwqw-apm6x56xAY3X7Y5bU8-1fSKr43jIgjx2pTGGfnaGFAdO3aTqXYVzkWU8-5FghICDBrkNneroVPEuSEyereOS7ov_camYc3wtK_JstrkvrlwrnqlrsvbkrC2hfjl3Ox6M2d6VKvovL-Sfb0FDsncEfZHEjaUHu9iB54XEgPvqcEaduhznQ
X-User-Id: 192746
X-Correlation-Id: fdea62fd-3027-4c0b-9998-68056c739bed
Sec-Ch-Ua: "Not:A-Brand";v="24", "Chromium";v="134"
X-Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMjI1NDYsIm5iZiI6MTc1MzExODk0Niwic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzExODk0Nn0.VxG9Z0l7NVm3I-OrhnJYwkS5ih6ukMsbn8n_iUIbqkyvxWMyazlBrbeXrtNMiVwHVO5XtqnPsaAFNBAwlHmNhYvkza4wVBS0YbtAAi3POxPmdUkv9YVMOiCe6PHcCheGv4WbtgoeS_ROFSTc9ecjWUyTifeDBPtAcwqw-apm6x56xAY3X7Y5bU8-1fSKr43jIgjx2pTGGfnaGFAdO3aTqXYVzkWU8-5FghICDBrkNneroVPEuSEyereOS7ov_camYc3wtK_JstrkvrlwrnqlrsvbkrC2hfjl3Ox6M2d6VKvovL-Sfb0FDsncEfZHEjaUHu9iB54XEgPvqcEaduhznQ
Sec-Ch-Ua-Mobile: ?0
X-Username: lucas.neris
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36
Accept: */*
Content-Type: application/json
Origin: https://extranet.grupoboticario.com.br
Sec-Fetch-Site: cross-site
Sec-Fetch-Mode: cors
Sec-Fetch-Dest: empty
Referer: https://extranet.grupoboticario.com.br/
Accept-Encoding: gzip, deflate, br
Accept-Language: en-US,en;q=0.9,pt;q=0.8
Priority: u=1, i

```


```
RESPONSE

HTTP/2 200 OK
Date: Mon, 21 Jul 2025 17:37:12 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 1822
Apigw-Requestid: OEgfch97IAMEb8g=
Content-Security-Policy: default-src 'self';base-uri 'self';font-src 'self' https: data:;form-action 'self';frame-ancestors 'self';img-src 'self' data:;object-src 'none';script-src 'self';script-src-attr 'none';style-src 'self' https: 'unsafe-inline';upgrade-insecure-requests
Cross-Origin-Opener-Policy: same-origin
Cross-Origin-Resource-Policy: same-origin
Origin-Agent-Cluster: ?1
Referrer-Policy: no-referrer
Strict-Transport-Security: max-age=15552000; includeSubDomains
X-Content-Type-Options: nosniff
X-Dns-Prefetch-Control: off
X-Download-Options: noopen
X-Frame-Options: SAMEORIGIN
X-Permitted-Cross-Domain-Policies: none
X-Xss-Protection: 0
Vary: Origin
Access-Control-Allow-Origin: https://extranet.grupoboticario.com.br
Access-Control-Allow-Credentials: true
Access-Control-Expose-Headers: authorization,correlationid,user,userid,x-application-error,x-authorization,x-correlation-id,x-user-id,x-username

{"expireIn":"2025-07-21 15:37:12","fileUrl":"https://prd-mar-job-async-processed-result.s3.amazonaws.com/CONSULTA_DE_ESTOQUE_%5B23259%5D_20250721143040.zip?X-Amz-Security-Token=IQoJb3JpZ2luX2VjEML%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FwEaCXVzLWVhc3QtMSJGMEQCIEASUujQ%2FtCImfTGtEYmHbbVbtpZcWp34K%2B6MgsI1J2sAiAifDpcBjmCvkllY166oPu3v3%2FkwXyrtK88mS3L5SCN%2FiqXBQjb%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F8BEAEaDDUxMjMyNDIwNTQ1MyIMWNMlCRX95TCRCH9fKusEaLkVVh870OrqxfNTb6jCMKHhQqP27NI6jIV%2B7Bd4aLaDOz3w2FeDlfsuhMSGeLFzUdNFzQkVW2HbItET33GUutQC2bBiZBcv46nP8FKxZDwlT3pqtZMrsIQFHMcdqRiTLMkL13NHy6JoSdIsjz3aKaN136CsfrsxA9SsgbZSjOBp3cG3s6UOiC8lD6q2A%2BrH7l2Z8%2BSq%2Fal6Kn3%2BmNMP8k2cUXC6fmj%2BHEn3prr315mfQFin%2FX4wOgbwNbtR8obEmM3DZO11KYp%2F8affdzgavLKrJ2%2FKAi5OvzdvfOd%2FG%2BG3rqPuA%2BfMOB%2FTqljXDmMYRJ5O0g9pAuINmPiwm8e5tAi6AP9FVaQeeT6aa3w4KD0HfLZlPjjpSWkTlIB31cmdwYROcu3HAR89g0T7lwQCGwjqnlvQUHfQA6X8W91F4OeU2%2Fs%2FGe2JfzGS6yrj0wb%2ByYD%2FJu6Lw828rSVzYCciPis5CE0dLcGQWXCA2vBC5CBzMVBiK9x0gzrZkvFtDY%2BBfrCznkz3aGk1AGbFLIDkjXrm4RhZm3RJRisLe2VItFvLSxeE2SWVKIyMsY4zoy5cROrYi0bvmEUOWkWv8sPYxVcJxEguF6Fl0PnRutHHrPAEMPBgGmJPhr%2BQy5dEoD%2F3HlbPxPNSzplaWj%2FUyMhKlfwy%2F9nnyDDli%2Bwk3IJ%2FJILrJBqoiHjFL1vXFBNGa3%2BTfEr7yIb6mRBPK0DIeTN56j%2B7iMjiA4KrhZiuxZLBxC%2BbHhwO1Cx5V%2B4qEteIb%2FIxnLFZ9zViVzAhCEEiOYLKDfqSEtuYbrrqrbrUj4TC6fU3rhk5cQhIYZccmTDI9fnDBjqcAdh7fYJ6fEZEwnhtWaiEexUIgDfqiy9QtNIDx8r7P6IrmYzp3ngWousWRhnFT3ExuaKAWpQEkdmilIg2KSCd3rKdOqJUTPFKrG%2B9btFI%2BwWdWAFdtM14TCuQSwrqmhRg2%2FqiqlcaCfAhfrj%2B1ZA%2F2LT47d%2FnwlXONImCjqxJTjLt85rK3DhYmfnvCqDy%2BaZKWWm732D9STw1nNbkHw%3D%3D&X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Date=20250721T173712Z&X-Amz-SignedHeaders=host&X-Amz-Credential=ASIAXOSHG7OG2MAIAXTF%2F20250721%2Fus-east-1%2Fs3%2Faws4_request&X-Amz-Expires=3600&X-Amz-Signature=f5e6542e4bab2cb83ca3e762c041ebf19646797c313ca7174abfc431951a9834"}
```
