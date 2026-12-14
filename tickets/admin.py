
from django.contrib import admin
from .models import Ticket, TicketActivity, TicketNotification, TicketComment, TicketResponse


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = (
        'subject',
        'customer_name',
        'category',
        'priority',
        'status',
        'created_at',
    )

    list_filter = ('category', 'priority', 'status')
    search_fields = ('subject', 'customer_name', 'customer_email')
    ordering = ('-created_at',)
    
    
    admin.site.register(TicketActivity)
    admin.site.register(TicketNotification)
    
@admin.register(TicketComment)
class TicketCommentAdmin(admin.ModelAdmin):
        list_display = ('ticket', 'author', 'created_at')
        search_fields = ('ticket__subject', 'author__username', 'comment')
        list_filter = ('created_at',)
        
@admin.register(TicketResponse)
class TicketResponseAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'author', 'created_at')
    search_fields = ('ticket__subject', 'message', 'author__username')
    list_filter = ('created_at',)
    