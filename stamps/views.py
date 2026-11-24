from pathlib import Path

from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import StampSaveForm, UploadForm
from .services import (PARSERS, DataError, read_all_files,
                       save_stamps, validate_items)


def stamp_add(request):
    form = StampSaveForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = dict(form.cleaned_data)
        fmt = data.pop('file_format')
        stamp = {k: (v if isinstance(v, int) else str(v)) for k, v in data.items()}
        name = save_stamps([stamp], fmt)
        messages.success(request, f'Данные сохранены в файл {name}.')
        return redirect('stamp_list')
    return render(request, 'stamps/form.html', {
        'form': form, 'title': 'Добавить марку', 'button': 'Сохранить',
    })


def stamp_upload(request):
    form = UploadForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        uploaded = form.cleaned_data['file']
        ext = Path(uploaded.name).suffix.lower()
        try:
            stamps = validate_items(PARSERS[ext](uploaded.read()))
        except DataError as e:
            for msg in e.messages:
                messages.error(request, msg)
            messages.error(request, 'Файл не прошёл проверку и был отклонён (не сохранён).')
        else:
            name = save_stamps(stamps, ext[1:])
            messages.success(request, f'Файл принят и сохранён как {name}.')
            return redirect('stamp_list')
    return render(request, 'stamps/form.html', {
        'form': form, 'title': 'Загрузить файл', 'button': 'Загрузить',
        'multipart': True,
    })


def stamp_list(request):
    return render(request, 'stamps/list.html', {'files': read_all_files()})