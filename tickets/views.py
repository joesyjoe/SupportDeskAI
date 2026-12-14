from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone

from .models import Ticket, TicketActivity, TicketNotification, TicketComment, TicketResponse
from .forms import TicketForm
from agent.services import analyze_ticket

from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout

from django.contrib.auth import get_user_model
from datetime import timedelta

from django.db.models import Count, Avg, Q, F, ExpressionWrapper, DurationField
from django.db.models.functions import TruncMonth



# Dashboard
@login_required
def dashboard(request):
    total_tickets = Ticket.objects.count()

    open_tickets = Ticket.objects.filter(status='open').count()
    in_progress = Ticket.objects.filter(status='in_progress').count()
    resolved_tickets = Ticket.objects.filter(status='resolved').count()
    
    # Overdue tickets (older than 3 days and not resolved)
    overdue_tickets = Ticket.objects.exclude(
    status='resolved'
           ).filter(
        created_at__lte=timezone.now() - timedelta(days=3)
           ).count()
           
    urgent_tickets = Ticket.objects.exclude(
    status='resolved'
          ).filter(
        priority='urgent'
          ).count()
          
    urgent_ticket_list = Ticket.objects.exclude(
    status='resolved'
          ).filter(
        priority='urgent'
          ).order_by('-created_at')[:5]

    recent_tickets = Ticket.objects.order_by('-created_at')[:5]
    
    

    if total_tickets > 0:
        open_percentage = round((open_tickets / total_tickets) * 100)
        progress_percentage = round((in_progress / total_tickets) * 100)
        resolved_percentage = round((resolved_tickets / total_tickets) * 100)
    else:
        open_percentage = 0
        progress_percentage = 0
        resolved_percentage = 0

    context = {
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'in_progress': in_progress,
        'resolved_tickets': resolved_tickets,
        'recent_tickets': recent_tickets,
        'open_percentage': open_percentage,
        'progress_percentage': progress_percentage,
        'resolved_percentage': resolved_percentage,
        'overdue_tickets': overdue_tickets,
        'urgent_tickets': urgent_tickets,
        'urgent_ticket_list': urgent_ticket_list,
    }

    return render(request, 'tickets/dashboard.html', context)


# Ticket List
@login_required
def ticket_list(request):
    tickets = Ticket.objects.all().order_by('-created_at')

    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', '').strip()
    priority_filter = request.GET.get('priority', '').strip()
    category_filter = request.GET.get('category', '').strip()

    # Search by customer name, email or subject
    if search_query:
        from django.db.models import Q

        tickets = tickets.filter(
            Q(customer_name__icontains=search_query) |
            Q(customer_email__icontains=search_query) |
            Q(subject__icontains=search_query)
        )

    # Filter by status
    if status_filter:
        tickets = tickets.filter(status=status_filter)

    # Filter by priority
    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)

    # Filter by category
    if category_filter:
        tickets = tickets.filter(category=category_filter)

    context = {
        'tickets': tickets,
        'search_query': search_query,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'category_filter': category_filter,
        'status_choices': Ticket.STATUS_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
        'category_choices': Ticket.CATEGORY_CHOICES,
    }

    return render(request, 'tickets/ticket_list.html', context)


@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(
        assigned_to=request.user
    ).order_by('-created_at')

    search_query = request.GET.get('search', '').strip()
    status_filter = request.GET.get('status', '').strip()
    priority_filter = request.GET.get('priority', '').strip()
    category_filter = request.GET.get('category', '').strip()

    from django.db.models import Q

    if search_query:
        tickets = tickets.filter(
            Q(customer_name__icontains=search_query) |
            Q(customer_email__icontains=search_query) |
            Q(subject__icontains=search_query)
        )

    if status_filter:
        tickets = tickets.filter(status=status_filter)

    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)

    if category_filter:
        tickets = tickets.filter(category=category_filter)

    context = {
        'tickets': tickets,
        'search_query': search_query,
        'status_filter': status_filter,
        'priority_filter': priority_filter,
        'category_filter': category_filter,
        'status_choices': Ticket.STATUS_CHOICES,
        'priority_choices': Ticket.PRIORITY_CHOICES,
        'category_choices': Ticket.CATEGORY_CHOICES,
    }

    return render(request, 'tickets/ticket_list.html', context)



# Create Ticket
@login_required
def ticket_create(request):
    if request.method == 'POST':
        form = TicketForm(request.POST)

        if form.is_valid():
            ticket = form.save()

            TicketActivity.objects.create(
                ticket=ticket,
                performed_by=request.user,
                action='Ticket Created',
                description=f'Ticket created for customer {ticket.customer_name}.'
            )

            messages.success(request, 'Ticket created successfully!')
            return redirect('ticket_detail', ticket_id=ticket.id)

    else:
        form = TicketForm()

    return render(request, 'tickets/ticket_form.html', {'form': form})


# Ticket Details
@login_required
def ticket_detail(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    activities = ticket.activities.all().order_by('-created_at')
    
    User = get_user_model()

    context = {
        'ticket': ticket,
        'activities': activities,
        'staff_members': User.objects.filter(is_active=True),
    }

    return render(
        request,
        'tickets/ticket_detail.html',
        context
    )


# AI Ticket Analysis
@login_required
def ticket_analyze(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if request.method == 'POST':
        try:
            result = analyze_ticket(ticket)

            ticket.category = result['category']
            ticket.priority = result['priority']
            ticket.ai_sentiment = result['sentiment']
            ticket.ai_response = result['reply']

            ticket.save()

            TicketActivity.objects.create(
                ticket=ticket,
                performed_by=request.user,
                action='AI Analysis Completed',
                description=(
                    f"AI analyzed the ticket. "
                    f"Category: {ticket.get_category_display()}, "
                    f"Priority: {ticket.get_priority_display()}, "
                    f"Sentiment: {ticket.ai_sentiment}."
                )
            )

            messages.success(
                request,
                'AI analysis completed successfully!'
            )

        except Exception as e:
            messages.error(request, f'AI analysis failed: {str(e)}')

    return redirect('ticket_detail', ticket_id=ticket.id)


# Update Ticket Status
@login_required
def update_ticket_status(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if request.method == 'POST':
        new_status = request.POST.get('status')

        valid_statuses = [
            choice[0] for choice in Ticket.STATUS_CHOICES
        ]

        if new_status in valid_statuses:

            old_status = ticket.get_status_display()

            if ticket.status != new_status:

                ticket.status = new_status
                ticket.save(update_fields=['status', 'updated_at'])

                new_status_display = ticket.get_status_display()

                TicketActivity.objects.create(
                    ticket=ticket,
                    performed_by=request.user,
                    action='Status Updated',
                    description=(
                        f'Status changed from {old_status} '
                        f'to {new_status_display}.'
                    )
                )

            messages.success(
                request,
                'Ticket status updated successfully!'
            )

        else:
            messages.error(request, 'Invalid ticket status.')

    return redirect('ticket_detail', ticket_id=ticket.id)

#update_ticket_assignment

@login_required
def update_ticket_assignment(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if request.method == 'POST':
        User = get_user_model()

        staff_id = request.POST.get('assigned_to')

        if staff_id:
            staff_member = get_object_or_404(
                User,
                id=staff_id,
                is_active=True
            )
        else:
            staff_member = None

        old_assignee = (
            ticket.assigned_to.username
            if ticket.assigned_to else 'Unassigned'
        )

        new_assignee = (
            staff_member.username
            if staff_member else 'Unassigned'
        )

        if ticket.assigned_to != staff_member:
            ticket.assigned_to = staff_member
            ticket.save(update_fields=['assigned_to'])

            TicketActivity.objects.create(
                ticket=ticket,
                performed_by=request.user,
                action='Ticket Reassigned',
                description=(
                    f'Assignment changed from {old_assignee} '
                    f'to {new_assignee}.'
                )
            )

            # Notify the newly assigned staff member
            if staff_member and staff_member != request.user:
                TicketNotification.objects.create(
                    recipient=staff_member,
                    ticket=ticket,
                    message=(
                        f'You have been assigned a new ticket: '
                        f'{ticket.subject}'
                    )
                )

            messages.success(
                request,
                'Ticket assignment updated successfully!'
            )

    return redirect('ticket_detail', ticket_id=ticket.id)


@login_required
def notification_list(request):
    notifications = TicketNotification.objects.filter(
        recipient=request.user
    ).select_related('ticket')

    return render(
        request,
        'tickets/notifications.html',
        {'notifications': notifications}
    )
    
    
    

@login_required
def mark_notification_read(request, notification_id):
    notification = get_object_or_404(
        TicketNotification,
        id=notification_id,
        recipient=request.user
    )

    if request.method == 'POST':
        notification.is_read = True
        notification.save(update_fields=['is_read'])

    return redirect('notification_list')


@login_required
def mark_all_notifications_read(request):
    if request.method == 'POST':
        TicketNotification.objects.filter(
            recipient=request.user,
            is_read=False
        ).update(is_read=True)

    return redirect('notification_list')


@login_required
def add_ticket_comment(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if request.method == 'POST':
        comment_text = request.POST.get('comment', '').strip()

        if comment_text:
            TicketComment.objects.create(
                ticket=ticket,
                author=request.user,
                comment=comment_text
            )

            TicketActivity.objects.create(
                ticket=ticket,
                performed_by=request.user,
                action='Internal Comment Added',
                description='An internal staff comment was added.'
            )

            messages.success(request, 'Internal comment added successfully!')
        else:
            messages.error(request, 'Comment cannot be empty.')

    return redirect('ticket_detail', ticket_id=ticket.id)


@login_required
def add_ticket_response(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)

    if request.method == 'POST':
        response_message = request.POST.get('message', '').strip()

        if response_message:
            TicketResponse.objects.create(
                ticket=ticket,
                author=request.user,
                message=response_message
            )

            TicketActivity.objects.create(
                ticket=ticket,
                performed_by=request.user,
                action='Customer Response Added',
                description='A customer response was recorded.'
            )

            messages.success(
                request,
                'Customer response recorded successfully!'
            )
        else:
            messages.error(
                request,
                'Response message cannot be empty.'
            )

    return redirect('ticket_detail', ticket_id=ticket.id)


# Ticket Analytics
@login_required
def ticket_analytics(request):
    User = get_user_model()

    # Basic ticket statistics
    total_tickets = Ticket.objects.count()
    open_tickets = Ticket.objects.filter(status='open').count()
    in_progress = Ticket.objects.filter(status='in_progress').count()
    resolved_tickets = Ticket.objects.filter(status='resolved').count()

    # Resolution rate
    resolution_rate = (
        round((resolved_tickets / total_tickets) * 100)
        if total_tickets else 0
    )

    # Average resolution time
    resolved_with_duration = Ticket.objects.filter(
        status='resolved'
    ).annotate(
        resolution_duration=ExpressionWrapper(
            F('updated_at') - F('created_at'),
            output_field=DurationField()
        )
    )

    average_duration = resolved_with_duration.aggregate(
        average=Avg('resolution_duration')
    )['average']

    average_resolution_days = (
        round(average_duration.total_seconds() / 86400, 1)
        if average_duration else 0
    )

    # Monthly ticket trends (last 6 months)
    six_months_ago = timezone.now() - timedelta(days=180)

    monthly_data = (
        Ticket.objects.filter(created_at__gte=six_months_ago)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    monthly_labels = [
        item['month'].strftime('%b %Y')
        for item in monthly_data
    ]

    monthly_counts = [
        item['total']
        for item in monthly_data
    ]

    # Tickets by category
    category_data = (
        Ticket.objects.values('category')
        .annotate(total=Count('id'))
        .order_by('category')
    )

    category_labels = [
        dict(Ticket.CATEGORY_CHOICES).get(item['category'], item['category'])
        for item in category_data
    ]

    category_counts = [
        item['total']
        for item in category_data
    ]

    # Tickets by priority
    priority_data = (
        Ticket.objects.values('priority')
        .annotate(total=Count('id'))
        .order_by('priority')
    )

    priority_labels = [
        dict(Ticket.PRIORITY_CHOICES).get(item['priority'], item['priority'])
        for item in priority_data
    ]

    priority_counts = [
        item['total']
        for item in priority_data
    ]

    # Staff workload and performance
    staff_performance = User.objects.filter(
        assigned_tickets__isnull=False,
        is_active=True
    ).annotate(
        total_assigned=Count('assigned_tickets', distinct=True),
        resolved_count=Count(
            'assigned_tickets',
            filter=Q(assigned_tickets__status='resolved'),
            distinct=True
        )
    ).order_by('-total_assigned')

    context = {
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'in_progress': in_progress,
        'resolved_tickets': resolved_tickets,
        'resolution_rate': resolution_rate,
        'average_resolution_days': average_resolution_days,

        'monthly_labels': monthly_labels,
        'monthly_counts': monthly_counts,

        'category_labels': category_labels,
        'category_counts': category_counts,

        'priority_labels': priority_labels,
        'priority_counts': priority_counts,

        'staff_performance': staff_performance,
    }

    return render(request, 'tickets/analytics.html', context)

