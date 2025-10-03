from django.contrib import admin
from .models import PrintRequest

@admin.register(PrintRequest)
class PrintRequestAdmin(admin.ModelAdmin):
    list_display = ('name','email','status','created_at','file_type')
    list_filter = ('status','file_type')
    search_fields = ('name','email','turma')
