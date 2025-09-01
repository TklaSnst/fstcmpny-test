from django.contrib import admin
from .models import Status, TransactionType, Category, Subcategory, CashFlow


@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    ordering = ['name']


@admin.register(TransactionType)
class TransactionTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']
    ordering = ['name']


class SubcategoryInline(admin.TabularInline):
    model = Subcategory
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'subcategories_count', 'created_at']
    search_fields = ['name']
    ordering = ['name']
    inlines = [SubcategoryInline]
    
    def subcategories_count(self, obj):
        return obj.subcategories.count()
    subcategories_count.short_description = 'Количество подкатегорий'


@admin.register(Subcategory)
class SubcategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'created_at']
    list_filter = ['category']
    search_fields = ['name', 'category__name']
    ordering = ['category', 'name']


@admin.register(CashFlow)
class CashFlowAdmin(admin.ModelAdmin):
    list_display = [
        'date', 'status', 'transaction_type', 'category', 
        'subcategory', 'amount', 'created_at'
    ]
    list_filter = [
        'date', 'status', 'transaction_type', 'category', 
        'subcategory', 'created_at'
    ]
    search_fields = [
        'comment', 'status__name', 'transaction_type__name',
        'category__name', 'subcategory__name'
    ]
    date_hierarchy = 'date'
    ordering = ['-date', '-created_at']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('date', 'status', 'transaction_type')
        }),
        ('Категоризация', {
            'fields': ('category', 'subcategory')
        }),
        ('Финансовая информация', {
            'fields': ('amount', 'comment')
        }),
        ('Системная информация', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
