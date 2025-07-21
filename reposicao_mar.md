# Request para criar o relatório

```
REQUEST

POST /api/orderdraft/export/SEM HTTP/2
Host: mar-orders-bff-api.demanda-abastecimento.grupoboticario.digital
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0
Accept: */*
Accept-Language: en-US
Accept-Encoding: gzip, deflate, br
Referer: https://extranet.grupoboticario.com.br/
Authorization: Basic b2NVc2VySW50ZXJuYWw6Nk5RV0BOU2M1anpEUy1oeg==
Content-Type: application/json
X-Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMTExMjcsIm5iZiI6MTc1MzEwNzUyNywic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzEwNzUyN30.QHo4_m40tRruIo1tG24qEHEZZ7sKBJOiw19c3G4CBAyLLNRRgtytsBKPnUlNTI0MBetKJ2EXThdGV-_Y-eGhiMy2s0I8upX1j-SuN_lCr3PcJl-q_FVWfNvjOWnp5oD6E69fsTktyWyF27xahQpWEnb1ze5q0hBpJJjGYn23WlvC_rtGHh1LNiV5xHrqxuEklNVXDSLmsVUF2Pq3vusba0vsFr0O9JRYbJla73CqNFFESTQzyYgGB7z0-3LIBCy4iUQeL-TXzZCT7c7tfUy0egexc5GH1It94E_hzT8rjbcVweRFwOoqMAo5WDKcRBdxPK45vrETtpYDEJ9aVe1xnQ
X-Correlation-Id: 4be393c9-5639-4869-8c0c-19b16ce976d5
X-User-Id: 192746
X-Username: lucas.neris
Content-Length: 1098
Origin: https://extranet.grupoboticario.com.br
Sec-Fetch-Dest: empty
Sec-Fetch-Mode: cors
Sec-Fetch-Site: cross-site
Priority: u=0
Pragma: no-cache
Cache-Control: no-cache
Te: trailers

{"storeCodes":[23259,910030,22241,22455,13050,5668,13045,22013,22001,22012,21002,22011,17318,14618,13401,35779,13837,13841,35777,14226,35780,900858,35774,35775,35776,20040,20041,8033,7731,8032,4335,4336,4338,4339,5959,7444,6058,12425,12446,12529,12535,12762,12763,12921,910235,22242,23092,22628,22015,22014,13765,21825,18870,20022,21302,21344],"cpId":10145,"fileType":"XLSX","userId":"192746","metadata":{"storeCodes":["23259","910030","22241","22455","13050","5668","13045","22013","22001","22012","21002","22011","17318","14618","13401","35779","13837","13841","35777","14226","35780","900858","35774","35775","35776","20040","20041","8033","7731","8032","4335","4336","4338","4339","5959","7444","6058","12425","12446","12529","12535","12762","12763","12921","910235","22242","23092","22628","22015","22014","13765","21825","18870","20022","21302","21344"]},"filterHistoricPeriod":"12 Meses","itemFiltersExport":{"analyzed":null,"brandGroupCode":null,"isCritical":null,"itemStatus":null,"promotion":null,"purchaseSuggestion":null,"salesCurve":null,"subCategoryCode":null,"codeProductLine":null}}
```

```
RESPONSE

HTTP/2 201 Created
Date: Mon, 21 Jul 2025 14:42:11 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 59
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
Access-Control-Allow-Origin: *
Access-Control-Allow-Credentials: true
Access-Control-Expose-Headers: X-Application-Error, X-Correlation-Id, X-Username, X-User-Id

{"requestId":"687e51c3614e7a0d5f0bb77e","status":"CREATED"}
```

Temos que mandar os parâmetros de `storeCodes`, `fileType: "XLSX"`, `filterHistoricPeriod: "12 Meses"`.

Estamos interessados no `{"requestId":"687e51c3614e7a0d5f0bb77e","status":"CREATED"}`


# Request para saber status dos relatórios

```
REQUEST

GET /api/orderdraft/export/SEM/sidebar?userId=192746&viewed=true HTTP/2
Host: mar-orders-bff-api.demanda-abastecimento.grupoboticario.digital
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0
Accept: */*
Accept-Language: en-US
Accept-Encoding: gzip, deflate, br
Referer: https://extranet.grupoboticario.com.br/
Authorization: Basic b2NVc2VySW50ZXJuYWw6Nk5RV0BOU2M1anpEUy1oeg==
X-Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMTExMjcsIm5iZiI6MTc1MzEwNzUyNywic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzEwNzUyN30.QHo4_m40tRruIo1tG24qEHEZZ7sKBJOiw19c3G4CBAyLLNRRgtytsBKPnUlNTI0MBetKJ2EXThdGV-_Y-eGhiMy2s0I8upX1j-SuN_lCr3PcJl-q_FVWfNvjOWnp5oD6E69fsTktyWyF27xahQpWEnb1ze5q0hBpJJjGYn23WlvC_rtGHh1LNiV5xHrqxuEklNVXDSLmsVUF2Pq3vusba0vsFr0O9JRYbJla73CqNFFESTQzyYgGB7z0-3LIBCy4iUQeL-TXzZCT7c7tfUy0egexc5GH1It94E_hzT8rjbcVweRFwOoqMAo5WDKcRBdxPK45vrETtpYDEJ9aVe1xnQ
X-Correlation-Id: 4be393c9-5639-4869-8c0c-19b16ce976d5
X-User-Id: 192746
X-Username: lucas.neris
Origin: https://extranet.grupoboticario.com.br
Sec-Fetch-Dest: empty
Sec-Fetch-Mode: cors
Sec-Fetch-Site: cross-site
Priority: u=4
Pragma: no-cache
Cache-Control: no-cache
Te: trailers
```

```
RESPONSE

HTTP/2 200 OK
Date: Mon, 21 Jul 2025 14:25:22 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 1638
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
Access-Control-Allow-Origin: *
Access-Control-Allow-Credentials: true
Access-Control-Expose-Headers: X-Application-Error, X-Correlation-Id, X-Username, X-User-Id

{"items":[{"requestId":"687e48d8cf52e51aa400b3a2","status":"SUCCESS","message":null,"viewed":true,"downloadCount":2,"fileName":"DRAFT_PDVS_SEM_23259_20250721110408.zip","metadata":{"storeCodes":["23259"],"create_at":"2025-07-21 11:04:08","updated_at":"2025-07-21 11:25:18"}},{"requestId":"687e3f218b3f5f1eacc7ebaf","status":"ERROR","message":null,"viewed":true,"downloadCount":0,"fileName":null,"metadata":{"storeCodes":["23259","910030","22241","22455","13050","5668","13045","22013","22001","22012","21002","22011","17318","14618","13401","35779","13837","13841","35777","14226","35780","900858","35774","35775","35776","20040","20041","8033","7731","8032","4335","4336","4338","4339","5959","7444","6058","12425","12446","12529","12535","12762","12763","12921","910235","22242","23092","22628","22015","22014","13765","21825","18870","20022","21302","21344"],"create_at":"2025-07-21 10:22:41","updated_at":"2025-07-21 11:22:45"}},{"requestId":"687a78137acfc91c617b423e","status":"SUCCESS","message":null,"viewed":true,"downloadCount":3,"fileName":"DRAFT_PDVS_SEM_23259-21344_20250718133635.xlsx","metadata":{"storeCodes":["23259","910030","22241","22455","13050","5668","13045","22013","22001","22012","21002","22011","17318","14618","13401","35779","13837","13841","35777","14226","35780","900858","35774","35775","35776","20040","20041","8033","7731","8032","4335","4336","4338","4339","5959","7444","6058","12425","12446","12529","12535","12762","12763","12921","910235","22242","23092","22628","22015","22014","13765","21825","18870","20022","21302","21344"],"create_at":"2025-07-18 13:36:35","updated_at":"2025-07-21 11:18:07"}}]}
```

Dado o usuário `lucas.neris`, são constantes:

* `X-User-Id: 192746`
* `X-Correlation-Id: 4be393c9-5639-4869-8c0c-19b16ce976d5`
* `Authorization: Basic b2NVc2VySW50ZXJuYWw6Nk5RV0BOU2M1anpEUy1oeg==`, o **base64** converte para `ocUserInternal:6NQW@NSc5jzDS-hz`.

Estamos interessados no `requestId` que já tinhamos antes que tem `status: SUCCESS`.


# Obter URL de download

```
REQUEST

GET /api/orderdraft/export/687e48d8cf52e51aa400b3a2/download?redirect=false HTTP/2
Host: mar-orders-bff-api.demanda-abastecimento.grupoboticario.digital
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:140.0) Gecko/20100101 Firefox/140.0
Accept: */*
Accept-Language: en-US
Accept-Encoding: gzip, deflate, br
Referer: https://extranet.grupoboticario.com.br/
Authorization: Basic b2NVc2VySW50ZXJuYWw6Nk5RV0BOU2M1anpEUy1oeg==
X-Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMTExMjcsIm5iZiI6MTc1MzEwNzUyNywic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzEwNzUyN30.QHo4_m40tRruIo1tG24qEHEZZ7sKBJOiw19c3G4CBAyLLNRRgtytsBKPnUlNTI0MBetKJ2EXThdGV-_Y-eGhiMy2s0I8upX1j-SuN_lCr3PcJl-q_FVWfNvjOWnp5oD6E69fsTktyWyF27xahQpWEnb1ze5q0hBpJJjGYn23WlvC_rtGHh1LNiV5xHrqxuEklNVXDSLmsVUF2Pq3vusba0vsFr0O9JRYbJla73CqNFFESTQzyYgGB7z0-3LIBCy4iUQeL-TXzZCT7c7tfUy0egexc5GH1It94E_hzT8rjbcVweRFwOoqMAo5WDKcRBdxPK45vrETtpYDEJ9aVe1xnQ
X-Correlation-Id: 4be393c9-5639-4869-8c0c-19b16ce976d5
X-User-Id: 192746
X-Username: lucas.neris
Origin: https://extranet.grupoboticario.com.br
Sec-Fetch-Dest: empty
Sec-Fetch-Mode: cors
Sec-Fetch-Site: cross-site
Priority: u=0
Pragma: no-cache
Cache-Control: no-cache
Te: trailers
```

```
RESPONSE

HTTP/2 200 OK
Date: Mon, 21 Jul 2025 14:25:18 GMT
Content-Type: application/json; charset=utf-8
Content-Length: 1813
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
Access-Control-Allow-Origin: *
Access-Control-Allow-Credentials: true
Access-Control-Expose-Headers: X-Application-Error, X-Correlation-Id, X-Username, X-User-Id

{"fileUrl":"https://prd-mar-job-async-processed-result.s3.amazonaws.com/DRAFT_PDVS_SEM_23259_20250721110408.zip?X-Amz-Security-Token=IQoJb3JpZ2luX2VjEL%2F%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FwEaCXVzLWVhc3QtMSJHMEUCIHi%2BYQeZx4dNiX4nlrhgGL%2F4QL%2Fqvbl1KD5ShPTTPgyTAiEAmNgl12vI5HoF%2FjfG04UAiYCR9y9%2F3FPLCvjxYbvvZfgqlwUI2P%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FARABGgw1MTIzMjQyMDU0NTMiDLffyiKbMNv7u4FGeSrrBIK2%2FZy7A3%2F3YZIcR%2BL8OxeSH1HxsAIIpO6bduwKtsRjlmLBd7ZnmzPStgMWuFo2XCmcUeHGUzULX86VuPxTqUU8%2BIlHFp3eQlNyh3POHjzZTbaJz6ibzQYXeBqd9CnG5kWh6%2BGYsJo6wGsoe1AyFNUr7A6m%2F0hUS64H6pb5PDBfM7bwPmuT5BqPSGCObd6X%2FEZ5O0qiAw%2BuuRgbZj6Q1XtzJka7GcsEcT2u3Z2BHlsp%2FEEgGd7SyNd3Qi7XO36lB%2FcJfQLKpYayqHhOYuJEEyrWl8aAwlT3IvCWZielGdLua%2Bi0uJHgsGW16ihVSSXd9VNIJBEUAXjgSNw05hZrc0MHBlz8OoqyeAZKpylO2e5twqWrh%2Fu33Zfj9pVu%2FxKQM6jZdGe%2FCRdB8ny1zOI56N%2BCsnINFN5HQPqUoXL9qmj%2FcfPW8Wk15O%2BCCaL7yiKhM98QlyYq6N0cM8%2B2eR5K%2FvT2JFW5bcwWHPRAKBOUXPn%2FgcRVlf8p%2FOnJgwc4Vkkd5mPGjkQ5T2Hz%2BD87ZqjrbCjxK695lIjDyoYWYUyE0szzjYEYuGXgw45TCYjk%2BLg9aM%2BPKzPSg8uSFTDqQx%2F6xsOrzic5eYC3Y44J%2FtQtHb5XBWx1S3Ro1xX5AuCW8yQWZBkv9zvHosPkii8119njUx9qU8msLtCVYAPMRHVpTZiWXmGCTofh4UjHNMhw1TtEjbblxES91Dh%2Bew8nLW9SasvqQrEMtmgigxVMYkS9rJMcoVBoP07RfGFCZHKToctZQEo%2Br67LE%2F3URd2t2uByzEr%2FNu7x5ir2ULsgyfJtTk%2BaNDwbBqka7Nf7E1Qwzpv5wwY6mwGuYV4KkfkMmucCcliwVoUxyUbpx2oV9vg72hUsG%2FnnqrUSRw4qo4vuvHqdSlKkueBK8QgbV3HtV%2FlEe2ON6rMOrbSlqhLvi%2Fd0yOdyGq3Cdcw9u1tJY%2FrYKnGYLNjCk7WNH80cIrGbjkPfmzL7OV1CkHwvej8pLpa6UwBgtIYEuiL1Eaxka8kH5u7sTZfP2wpaa3U4xA8EXgpO8Q%3D%3D&X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Date=20250721T142518Z&X-Amz-SignedHeaders=host&X-Amz-Credential=ASIAXOSHG7OGWGU3CNRW%2F20250721%2Fus-east-1%2Fs3%2Faws4_request&X-Amz-Expires=3600&X-Amz-Signature=4b0c6e447bcd79a0079a5fa66e56f58f81b63726468f90cf4ff6b9ca1933acfa","expireIn":"2025-07-21 12:25:18"}
```

O `fileUrl` é o arquivo para baixar.



# Curl gerar relatório MAR Estoque

```
REQUEST

curl 'https://mar-api-gateway-front.demanda-abastecimento.grupoboticario.digital/orders-bff/api/export/STOCK' \
  -H 'accept: */*' \
  -H 'accept-language: pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7' \
  -H 'authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMTM2ODcsIm5iZiI6MTc1MzExMDA4Nywic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzExMDA4N30.LnUlMU2l3L0G2Zqawi3BGKWXmPYeQ2YSbW3GFW5QzENcP9vCjzemhINwziv6uajsZVb2kTa4t3GDvApmaTjkaVgGLtwHoJsX3TllabCc3xhOuOcSQmMX3iPHeueTRQM2ay73nZAUGVndIi5N2W0AvfT7dPgXx7SMCyR5dk7VGT2qb--peVkvryHhUj_hs9o8vuzNH7NLxUA7eL2LM54mB_HqtPCXjufNOwXyQWcICRuPIPif4wxa6FyRjqh6AXQXvGtDXbQJZX8pTe2Qg-nZEsYYtY715h5V6zPvahUfwdsQj-CwBIq7oLZOfDvrYnnCS_N37ua5eN3xZV4iTnk_XQ' \
  -H 'content-type: application/json' \
  -H 'origin: https://extranet.grupoboticario.com.br' \
  -H 'priority: u=1, i' \
  -H 'referer: https://extranet.grupoboticario.com.br/' \
  -H 'sec-ch-ua: "Not)A;Brand";v="8", "Chromium";v="138", "Google Chrome";v="138"' \
  -H 'sec-ch-ua-mobile: ?0' \
  -H 'sec-ch-ua-platform: "Windows"' \
  -H 'sec-fetch-dest: empty' \
  -H 'sec-fetch-mode: cors' \
  -H 'sec-fetch-site: cross-site' \
  -H 'user-agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36' \
  -H 'x-authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6InV6YkJManZabTJxVDRsSERBZXdBX3Ewd2ZscTQtVGJnZmhVUzBBUE5HVzQiLCJ0eXAiOiJKV1QifQ.eyJhdWQiOiJhNmNkNGZlNi0zZDcxLTQ1NWEtYjk5ZC1mNDU4YTA3Y2MwZDEiLCJpc3MiOiJodHRwczovL2xvZ2luLmV4dHJhbmV0LmdydXBvYm90aWNhcmlvLmNvbS5ici8xZTYzOTJiZC01Mzc3LTQ4ZjAtOWE4ZS00NjdmNWIzODFiMTgvdjIuMC8iLCJleHAiOjE3NTMxMTM2ODcsIm5iZiI6MTc1MzExMDA4Nywic3ViIjoiMTc2Y2EzM2EtMzcxZC00NTc4LTlmMmUtOWQxZDM3YTJkODY3IiwiZW1haWwiOiJsdWNhcy5uZXJpc0BlLWJvdGljYXJpby5jb20uYnIiLCJuYW1lIjoiTHVjYXMgR2FicmllbCBEYSBTaWx2YSBOZXJpcyIsImdpdmVuX25hbWUiOiJMdWNhcyIsImZhbWlseV9uYW1lIjoiTmVyaXMiLCJleHRlbnNpb25fQ1BGIjoiMDQyMjgwNTUxMzMiLCJzdG9yZXMiOlsiMTM3NjUiXSwicm9sZXMiOlsiQ1JFRF9BRE0iLCJHQ19GUlFfQU5MIiwiR0NfTEVJVFVSQSIsIkxJVkVTX0ZEViIsIk1BUl9GUkFOUVVFQURPX0FETUlOIiwiUEJfQURNX1BBR0FET1IiLCJQR0lfR0VTVEFPX0NBTkFMX0xPSkEiLCJQR0lfR0VTVEFPX0NBTkFMX1ZEIiwiUEdJX1JFU1VMVEFET19QRFYiLCJQR0lfUkVTVUxUQURPX1BFU1NPQUwiLCJWRElfU1VGIl0sImNwIjoiMTAxNDUiLCJyZWdpc3RyYXRpb24iOiI4ODE0ODQ3MyIsImxpbnhvbXMiOiJjb2xhYm9yYWRvciIsImVtYWlsX3ZlcmlmaWVkIjoidHJ1ZSIsInNjcCI6ImV4dHJhbmV0LmFwaSIsImF6cCI6ImIzMDAxZTYwLWE4ZTAtNGRhOC04MmJhLWMzYTcwMTQwNWYwOCIsInZlciI6IjEuMCIsImlhdCI6MTc1MzExMDA4N30.LnUlMU2l3L0G2Zqawi3BGKWXmPYeQ2YSbW3GFW5QzENcP9vCjzemhINwziv6uajsZVb2kTa4t3GDvApmaTjkaVgGLtwHoJsX3TllabCc3xhOuOcSQmMX3iPHeueTRQM2ay73nZAUGVndIi5N2W0AvfT7dPgXx7SMCyR5dk7VGT2qb--peVkvryHhUj_hs9o8vuzNH7NLxUA7eL2LM54mB_HqtPCXjufNOwXyQWcICRuPIPif4wxa6FyRjqh6AXQXvGtDXbQJZX8pTe2Qg-nZEsYYtY715h5V6zPvahUfwdsQj-CwBIq7oLZOfDvrYnnCS_N37ua5eN3xZV4iTnk_XQ' \
  -H 'x-correlation-id: c52704ea-3cf8-4134-8ab2-cbb754c92e34' \
  -H 'x-user-id: 192746' \
  -H 'x-username: lucas.neris' \
  --data-raw '{"storeCodes":["13401"],"cpId":10145,"fileType":"XLSX","userId":"192746","metadata":{"storeCodes":["13401"],"userName":"LUCAS GABRIEL DA SILVA NERIS","fileFormattedName":"Consulta de estoque 21-07-2025 13401.XLSX","create_at":"2025-07-21T15:10:08.178Z","exportType":"STOCK"},"validateOnRequest":true}'
```

```
RESPONSE

{"id":"687e584eeae5907f1741eb99","status":"CREATED"}
```





