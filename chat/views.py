from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Message, User
from django.db.models import Q
from datetime import datetime
# Create your views here.

@login_required(login_url='/')
def friendList(request):
    data = User.objects.filter(is_verified=1).exclude(id=request.user.id)
    params = {"friendList":data}
    return render(request,"website/friendlist.html", params)

@login_required(login_url='/')
def chat(request,id=None):
    data = User.objects.filter(is_verified=1).exclude(id=request.user.id)
    users = User.objects.filter(is_verified=1, role="user").exclude(id=request.user.id,)
    chats = []
    user_room = None

    if id:
        chats = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver__id=id)) |
            (Q(receiver=request.user) & Q(sender__id=id))
        )
        chats = chats.order_by('timestamp')
        #Message.objects.filter(sender__id=id, receiver=request.user, is_read=False).update(is_read=True)
    user_last_messages = []
    for user in users:
        last_message = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=user)) |
            (Q(receiver=request.user) & Q(sender=user))
        ).order_by('-timestamp').first()
        user_last_messages.append({'user':user, 'last_message':last_message})

    # Sort user_last_messages by the timestamp of the last_message in descending order
    from django.utils import timezone
    user_last_messages.sort(key=lambda x: x['last_message'].timestamp if x['last_message'] else timezone.make_aware(timezone.datetime.min), reverse=True)
    print(" After sort user_last_messages=> ", user_last_messages)

    user_unread_counts = {}

    for user in users:
        count = Message.objects.filter(sender=user,receiver=request.user,is_read=False).count()
        user_unread_counts[user.id] = count

    if id:
        Message.objects.filter(sender__id=id,  receiver=request.user,  is_read=False).update(is_read=True)

    if id:
        user_room = User.objects.get(id=id)
    else:
        user_room = "self"
    params = {"room_name":user_room, 'chats':chats, 'users':users, 'user_last_messages':user_last_messages, 'user_unread_counts': user_unread_counts}
    return render(request,"website/chat.html", params)