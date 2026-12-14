
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('tickets/', views.ticket_list, name='ticket_list'),
    path('tickets/new/', views.ticket_create, name='ticket_create'),
    path('tickets/<int:ticket_id>/', views.ticket_detail, name='ticket_detail'), 
    path('tickets/<int:ticket_id>/analyze/', views.ticket_analyze, name='ticket_analyze'),
    
    path('tickets/<int:ticket_id>/update-status/', views.update_ticket_status,  name='update_ticket_status'),
    path('tickets/<int:ticket_id>/update-assignment/', views.update_ticket_assignment, name='update_ticket_assignment'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('notifications/', views.notification_list, name='notification_list'),
    
    path('notifications/<int:notification_id>/read/', views.mark_notification_read, name='mark_notification_read'),
    path('notifications/mark-all-read/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('tickets/<int:ticket_id>/add-comment/', views.add_ticket_comment, name='add_ticket_comment'),
    path('tickets/<int:ticket_id>/add-response/', views.add_ticket_response, name='add_ticket_response'),
    path( 'analytics/', views.ticket_analytics,  name='ticket_analytics'),
]
