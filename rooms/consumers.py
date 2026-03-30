import json
from channels.generic.websocket import AsyncWebsocketConsumer
import uuid

class RoomConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.room_group_name = f"room_{self.room_id}"

        # unique id for each user
        self.user_id = str(uuid.uuid4())

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

        # notify others
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "user_join",
                "user_id": self.user_id
            }
        )

    async def disconnect(self, close_code):
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "user_leave",
                "user_id": self.user_id
            }
        )

        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)

        data["from"] = self.user_id

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "signal_message",
                "data": data
            }
        )

    async def signal_message(self, event):
        await self.send(text_data=json.dumps(event["data"]))

    async def user_join(self, event):
        await self.send(text_data=json.dumps({
            "type": "join",
            "user_id": event["user_id"]
        }))

    async def user_leave(self, event):
        await self.send(text_data=json.dumps({
            "type": "leave",
            "user_id": event["user_id"]
        }))