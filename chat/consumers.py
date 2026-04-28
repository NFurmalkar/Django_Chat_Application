import json
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import User
from .models import Message, User
from asgiref.sync import sync_to_async
active_users = {}
class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):

        print("connect called")
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        user2 = self.room_name # receiver name
        user1 = self.scope['user'].id # sender name current user

        active_users[user1] = self.room_name
        self.room_group_name =f"chat_{''.join(sorted([str(user2),str(user1)]))}"
        print(self.room_group_name)
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)

        """New updated code """
        # ---------- USER GROUP (NEW) ----------
        self.user_group = f"user_{user1}"
        await self.channel_layer.group_add( self.user_group,self.channel_name)

        # MARK AS READ HERE (IMPORTANT)
        await self.mark_as_read(user1, user2)
        # STEP 2: Get updated unread count
        unread = await self.get_unread_count(user1, user2)

        # STEP 3: SEND UPDATED COUNT TO FRONTEND
        await self.channel_layer.group_send(
            f"user_{user1}",
            {
                "type": "chat.message",
                "sender": user2,
                "receiver": user1,
                "message": "",
                "unread_receiver": 0,
                "unread_sender": unread,
            }
        )

        await self.accept()


    async def disconnect(self, code):
        user1 = self.scope['user'].id
        active_users.pop(user1, None)
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)
        """new code"""
        await self.channel_layer.group_discard( self.user_group, self.channel_name)


    async def receive(self, text_data=None, bytes_data=None):
        text_data_json = json.loads(text_data)
        message = text_data_json['message']
        sender = self.scope['user']
        receiver = await self.get_receiver_user()
        # save messages
        await self.save_message(sender,receiver,message)

        # ONLY mark as read if user is actually in that chat
        receiver_active_chat = active_users.get(receiver.id)
        if str(receiver_active_chat) == str(sender.id):
            await self.mark_as_read(receiver.id, sender.id)

        unread_for_receiver = await self.get_unread_count(receiver.id, sender.id)
        unread_for_sender = await self.get_unread_count(sender.id, receiver.id)
        print("unread_sender :",unread_for_sender)
        print("unread_receiver :",unread_for_receiver)



        # await self.channel_layer.group_send(
        #     self.room_group_name,
        #     {
        #         'type':'chat.message',
        #         'sender':sender.id,
        #         'receiver':receiver.id,
        #         'message':message
        #     }
        # )
        payload = {
            'type': 'chat.message',
            'sender': sender.id,
            'receiver': receiver.id,
            'message': message,
            'unread_sender':unread_for_sender,
            'unread_receiver':unread_for_receiver
        }
        print(payload)
        # ---------- SEND TO ROOM (open chat) ----------
        await self.channel_layer.group_send(
            self.room_group_name,
            payload
        )

        # ---------- SEND TO BOTH USERS (sidebar / notifications) ----------
        await self.channel_layer.group_send(
            f"user_{sender.id}",
            payload
        )
        await self.channel_layer.group_send(
            f"user_{receiver.id}",
            payload
        )

    async def chat_message(self, event):
        message = event['message']
        sender = event['sender']
        receiver = event['receiver']
        await self.send(text_data=json.dumps({
            'sender':sender,
            'receiver':receiver,
            'message':message,
            'unread_receiver': event.get('unread_receiver', 0),
            'unread_sender': event.get('unread_sender', 0),

        }))

    @sync_to_async
    def get_receiver_user(self):
        return User.objects.get(id=self.room_name)

    @sync_to_async()
    def save_message(self,sender, receiver, message):
        Message.objects.create(sender=sender, receiver=receiver, content=message)

    @sync_to_async
    def get_unread_count(self, receiver_id, sender_id):
        return Message.objects.filter(receiver_id=receiver_id, sender_id=sender_id, is_read=False).count()

    @sync_to_async
    def mark_as_read(self, receiver_id, sender_id):
        Message.objects.filter(receiver_id=receiver_id,sender_id=sender_id,is_read=False).update(is_read=True)
