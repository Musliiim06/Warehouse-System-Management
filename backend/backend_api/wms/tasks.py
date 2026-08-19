from celery import shared_task

@shared_task
def print_label(picking_task_id):
    # заглушка — здесь будет реальная интеграция с принтером
    return f'Этикетка для задачи #{picking_task_id} отправлена на печать'