import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import bot


class RandomTeamsTest(unittest.IsolatedAsyncioTestCase):
    async def run_command(self, *ids):
        players = [SimpleNamespace(id=i, mention=f"<@{i}>", bot=False) for i in ids]
        message = SimpleNamespace(
            content="/teams " + " ".join(player.mention for player in players),
            mentions=players,
            channel=SimpleNamespace(send=AsyncMock()),
        )
        with patch.object(bot.client, "run"):
            bot.main()
        with patch("random.shuffle", side_effect=lambda items: items.reverse()):
            await bot.client.on_message(message)
        message.channel.send.assert_awaited_once()
        return message.channel.send.await_args.args[0]

    async def test_even_teams(self):
        result = await self.run_command(1, 2, 3, 4)
        self.assertEqual(result, "Team 1: <@4> <@3>\nTeam 2: <@2> <@1>")

    async def test_odd_teams_ignore_duplicate_players(self):
        result = await self.run_command(1, 2, 2, 3)
        self.assertEqual(result, "Team 1: <@3> <@2>\nTeam 2: <@1>")

    async def test_too_few_players(self):
        self.assertIn("at least two", await self.run_command(1, 1))
