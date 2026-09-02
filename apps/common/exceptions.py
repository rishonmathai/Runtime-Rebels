from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        custom_data = {
            'error': True,
            'message': '',
            'details': {},
            'status_code': response.status_code,
        }
        if isinstance(response.data, dict):
            custom_data['message'] = response.data.get('detail', 'An error occurred')
            custom_data['details'] = {k: v for k, v in response.data.items() if k != 'detail'}
        elif isinstance(response.data, list):
            custom_data['message'] = response.data[0] if response.data else 'An error occurred'
        else:
            custom_data['message'] = str(response.data)
        response.data = custom_data
    return response
