import json
from channels.generic.websocket import AsyncWebsocketConsumer

connected_clients = []


class SignalConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        self.room_group_name = "room_default"

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

        connected_clients.append(self.channel_name)
        count = len(connected_clients)

        print(f"[+] Ulandi: {self.channel_name} | Jami: {count}")

        if count >= 2:
            caller_channel = connected_clients[0]
            await self.channel_layer.send(caller_channel, {
                "type": "direct_message",
                "message": {"type": "start"}
            })
            print(f"[✓] 'start' → {caller_channel}")

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

        if self.channel_name in connected_clients:
            connected_clients.remove(self.channel_name)

        print(f"[-] Uzildi: {self.channel_name} | Qoldi: {len(connected_clients)}")

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "signal_message",
                "message": {"type": "peer_left"},
                "sender_channel": self.channel_name,
            }
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        print(f"[→] {data.get('type')} from {self.channel_name}")

        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "signal_message",
                "message": data,
                "sender_channel": self.channel_name,
            }
        )

    async def signal_message(self, event):
        if event["sender_channel"] == self.channel_name:
            return
        await self.send(text_data=json.dumps(event["message"]))

    async def direct_message(self, event):
        await self.send(text_data=json.dumps(event["message"]))