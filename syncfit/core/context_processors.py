from datetime import date


def global_context(request):
    return {
        'today': date.today(),
        'app_name': 'SyncFit',
    }