"""NÃO UTILIZADO ATUALMENTE"""
from typing import Dict, Any
from extranet.endpoints import Endpoint

def get_endpoint(name: str, new_params: Dict[str, Any] = {}) -> Endpoint | None:
    endpoints = {

        'loja_digital': Endpoint(
        label='loja_digital',
        route='https://gi-lojadigital.prd.franqueado.grupoboticario.digital/performance-indicators',
        key='sAO3i5LOxf8qQ4BfPcmf6COSTGSnUIR1k8dpskQ7',
        params={
            'aggregation': 'pdv',
            'orderBy': 'customerReferred',
            'order': 'DESC',
            'numPage': '1',
            'numRows': '7',
            'years': lambda dates: dates['years'],
            'pillars': 'Todos',
            'startCurrentDate': lambda dates: dates['startCurrentDate'],
            'endCurrentDate': lambda dates: dates['endCurrentDate'],
            'startPreviousDate': lambda dates: dates['startPreviousDate'],
            'endPreviousDate': lambda dates: dates['endPreviousDate'],
            'calendarType': 'calendar',
            'previousPeriodCycleType': 'retail-year',
            'previousPeriodCalendarType': 'retail-year',
            'hour': '00:00+-+23:00',
            'separationType': 'businessDays',
            'download': 'true'
        }),

        'segmentacao_base': Endpoint(
            label='segmentacao_base',
            route='https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-status',
            key='8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5',
            params={
                'aggregation': 'all',
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentCycle': '202510',
                'endCurrentCycle': '202510',
                'startPreviousCycle': '202410',
                'endPreviousCycle': '202410',
                'startCurrentDate': '2025-07-01',
                'endCurrentDate': '2025-07-16',
                'startPreviousDate': '2024-07-01',
                'endPreviousDate': '2024-07-16',
                'pdvs': '20022',
                'calendarType': 'cycle',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'retail-year',
                'hour': '00:00+-+14:00',
                'separationType': 'businessDays',
                'download': 'true'
            }),

        'monitoramento_base': Endpoint(
            label='extranet_monitoramento_base',
            route='https://backend-dashboards.prd.franqueado.grupoboticario.digital/base-monitoring-by-pdv',
            key='8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5',
            params={
                'orderBy': 'pdv',
                'order': 'DESC',
                'aggregation': 'pdv',
                'numRows': '7',
                'numPage': '1',
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentCycle': '202509',
                'endCurrentCycle': '202509',
                'startPreviousCycle': '202409',
                'endPreviousCycle': '202409',
                'startCurrentDate': '2025-07-01',
                'endCurrentDate': '2025-07-16',
                'startPreviousDate': '2024-07-01',
                'endPreviousDate': '2024-07-16',
                'calendarType': 'cycle',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'retail-year',
                'hour': '00:00+-+23:00',
                'separationType': 'businessDays',
                'download': 'true'
            }),

        'fidelidade': Endpoint(
            label='fidelidade',
            route='https://clube-fidelidade.prd.franqueado.grupoboticario.digital/coupon-with-redemption',
            key='bA2nuhyaij52oXw1fgOk31PDIOJymQj99LHJriIw',
            params={
                'aggregation': 'cp',
                'order': 'DESC',
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentDate': '2025-07-01',
                'endCurrentDate': '2025-07-16',
                'startPreviousDate': '2024-07-02',
                'endPreviousDate': '2024-07-17',
                'calendarType': 'calendar',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'retail-year',
                'hour': '00:00+-+23:00',
                'separationType': 'businessDays',
                'download': 'true'
            }),

        'id_cliente': Endpoint(
            label='id_cliente',
            route='https://backend-dashboards.prd.franqueado.grupoboticario.digital/client-id-indicator',
            key='8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5',
            params={
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentDate': '2025-07-01',
                'endCurrentDate': '2025-07-16',
                'startPreviousDate': '2024-07-02',
                'endPreviousDate': '2024-07-17',
                'calendarType': 'calendar',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'retail-year',
                'hour': '00:00+-+23:00',
                'separationType': 'businessDays',
                'download': 'true'
            }),

        'mobshop': Endpoint(
            label='mobshop',
            route='https://backend-dashboards.prd.franqueado.grupoboticario.digital/store-indicators',
            key='8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5',
            params={
                'orderBy': 'revenueVariationPercentage',
                'aggregation': 'cp',
                'order': 'DESC',
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentDate': '2025-07-01',
                'endCurrentDate': '2025-07-16',
                'startPreviousDate': '2024-07-02',
                'endPreviousDate': '2024-07-17',
                'calendarType': 'calendar',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'retail-year',
                'hour': '00:00+-+23:00',
                'separationType': 'businessDays',
                'download': 'true',
                'channels': 'LOJ'
            }),

        'omni': Endpoint(
            label='omni',
            route='https://omnichannel.prd.franqueado.grupoboticario.digital/omni-order-detail',
            key='ESFSTz8adu4OW3rPPjb6E8sML93vSeCi7LGfpFzr',
            params={
                'numPage': '1',
                'numRows': '7',
                'orderBy': 'approvalDate',
                'order': 'DESC',
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentDate': '2025-07-01',
                'endCurrentDate': '2025-07-16',
                'startPreviousDate': '2024-07-02',
                'endPreviousDate': '2024-07-17',
                'calendarType': 'calendar',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'retail-year',
                'hour': '00:00+-+23:00',
                'separationType': 'businessDays',
                'download': 'true'
            }),

        'optout': Endpoint(
            label='optout',
            route='https://backend-dashboards.prd.franqueado.grupoboticario.digital/opt-out-catalog-by-pdv',
            key='8V5pUI1u1y3dFASezqZYY6iZvkUXDHZO6Ol66ja5',
            params={
                'orderBy': 'optOut',
                'order': 'DESC',
                'numRows': '7',
                'numPage': '1',
                'totalPages': '1',
                'totalRows': '2',
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentCycle': '202510',
                'endCurrentCycle': '202510',
                'startPreviousCycle': '202410',
                'endPreviousCycle': '202410',
                'startCurrentDate': '2025-06-30',
                'endCurrentDate': '2025-07-20',
                'startPreviousDate': '2024-07-01',
                'endPreviousDate': '2024-07-21',
                'calendarType': 'cycle',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'retail-year',
                'hour': '00:00+-+23:00',
                'separationType': 'businessDays',
                'download': 'true'
            }),

        'servicos': Endpoint(
            label='servicos',
            route='https://servicos-em-loja.prd.franqueado.grupoboticario.digital/services-performed-by-pdv',
            key='LQzmPJFbWQM6E9XSeAL2214v4l4qhiG5Z19qsnca',
            params={
                'aggregation': 'pdv',
                'search': '',
                'orderBy': 'servicesPerformedQuantity',
                'order': 'DESC',
                'numPage': '1',
                'numRows': '7',
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentDate': '2025-07-01',
                'endCurrentDate': '2025-07-16',
                'startPreviousDate': '2025-06-01',
                'endPreviousDate': '2025-06-16',
                'calendarType': 'calendar',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'retail-year',
                'hour': '00:00+-+10:00',
                'separationType': 'businessDays',
                'download': 'true'
            }),

        'treinamentos': Endpoint(
            label='treinamentos',
            route='https://backend-core.prd.franqueado.grupoboticario.digital/export-file',
            key='Tm4EKwkniyqOeCnsxkfI4Av9Xj9YK9Q8saPexGM0',
            params={
                'years': '2025',
                'pillars': 'Todos',
                'startCurrentDate': '2025-12-07',  # Data de conclusão
                'endCurrentDate': '2025-12-07',    # Mesma data (apenas conclusão)
                'startPreviousDate': '2024-12-02',  # Data do ano anterior - 5 dias (365 dias antes - 5 dias)
                'endPreviousDate': '2024-12-08',    # Data do ano anterior + 1 dia (365 dias antes + 1 dia)
                'partial': 'YEAR_TO_DATE',
                'calendarType': 'calendar',
                'previousPeriodCycleType': 'retail-year',
                'previousPeriodCalendarType': 'custom',
                'hour': '00:00+-+23:00',
                'separationType': 'businessDays',
                'transfers': 'no-transfers'
            },
            custom_headers={
                'Revenue-Type': 'gross-revenue',
                'Cp-Code': '10145',
                'Dash-View-Name': 'trainings/selling-force'
            },
            json_get_method=lambda json_obj: json_obj['data'][0]['downloadUrl'])

    }

    endpoint = endpoints.get(name)
    if endpoint and new_params:
        endpoint.params.update(new_params)

    return endpoint if endpoint else None
