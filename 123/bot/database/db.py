import asyncio
from typing import Optional, Dict, Any, List
import aiohttp
from bot.config import SUPABASE_URL, SUPABASE_ANON_KEY


class SupabaseClient:
    def __init__(self):
        self.url = SUPABASE_URL
        self.key = SUPABASE_ANON_KEY
        self.headers = {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json"
        }

    async def get_user(self, tg_id: int) -> Optional[Dict[str, Any]]:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.url}/rest/v1/users?tg_id=eq.{tg_id}",
                headers=self.headers
            ) as response:
                data = await response.json()
                return data[0] if data else None

    async def create_user(self, tg_id: int, username: Optional[str] = None, lang: str = "ru") -> Dict[str, Any]:
        user_data = {
            "tg_id": tg_id,
            "username": username,
            "lang": lang,
            "coins": 100  # Initial balance of 100 coins (используем колонку 'coins' вместо 'balance')
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.url}/rest/v1/users",
                headers=self.headers,
                json=user_data
            ) as response:
                if not (200 <= response.status < 300):
                    try:
                        error_data = await response.json()
                        print(f"Error creating user {tg_id}: {error_data}")
                        raise Exception(f"Failed to create user: {error_data}")
                    except:
                        error_text = await response.text()
                        print(f"Error creating user {tg_id}: {error_text}")
                        raise Exception(f"Failed to create user: {error_text}")
                else:
                    # Success - try to get the created user data
                    try:
                        data = await response.json()
                        return data[0] if isinstance(data, list) else data
                    except:
                        # If no JSON response, create basic user dict
                        return {
                            "id": None,
                            "tg_id": tg_id,
                            "username": username,
                            "lang": lang,
                            "coins": 100
                        }

    async def update_user(self, tg_id: int, updates: Dict[str, Any]) -> None:
        print(f"Updating user {tg_id} with {updates}")  # Debug log
        async with aiohttp.ClientSession() as session:
            async with session.patch(
                f"{self.url}/rest/v1/users?tg_id=eq.{tg_id}",
                headers=self.headers,
                json=updates
            ) as response:
                print(f"Response status: {response.status}")  # Debug log
                if not (200 <= response.status < 300):
                    try:
                        error_data = await response.json()
                        print(f"Error response: {error_data}")
                    except:
                        error_text = await response.text()
                        print(f"Could not parse error response for status {response.status}: {error_text}")
                elif response.status == 200:
                    # If successful update returns data, log it
                    try:
                        data = await response.json()
                        print(f"Update successful, returned: {data}")
                    except:
                        pass  # Some 200 responses might not have JSON body

    async def get_active_dialog(self, user_id: str) -> List[Dict[str, Any]]:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.url}/rest/v1/dialog_history?user_id=eq.{user_id}&status=eq.active&order=created_at.asc",
                headers=self.headers
            ) as response:
                if not (200 <= response.status < 300):
                    try:
                        error_data = await response.json()
                        print(f"Error getting active dialog for user {user_id}: {error_data}")
                    except:
                        error_text = await response.text()
                        print(f"Error getting active dialog for user {user_id}: {error_text}")
                    return []  # Return empty list on error
                return await response.json()

    async def add_dialog_message(self, user_id: str, role: str, content: str, model: str) -> None:
        message_data = {
            "user_id": user_id,
            "role": role,
            "content": content,
            "model": model,
            "status": "active"
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.url}/rest/v1/dialog_history",
                headers=self.headers,
                json=message_data
            ) as response:
                if not (200 <= response.status < 300):
                    # Only try to parse JSON if it's a successful response with JSON content
                    try:
                        error_data = await response.json()
                        print(f"Warning: Dialog message API returned status {response.status}: {error_data}")
                    except:
                        error_text = await response.text()
                        print(f"Warning: Dialog message API returned status {response.status}: {error_text}")

    async def finish_dialog(self, user_id: str) -> None:
        async with aiohttp.ClientSession() as session:
            async with session.patch(
                f"{self.url}/rest/v1/dialog_history?user_id=eq.{user_id}&status=eq.active",
                headers=self.headers,
                json={"status": "finished"}
            ) as response:
                if not (200 <= response.status < 300):
                    try:
                        error_data = await response.json()
                        print(f"Warning: Finish dialog API returned status {response.status}: {error_data}")
                    except:
                        error_text = await response.text()
                        print(f"Warning: Finish dialog API returned status {response.status}: {error_text}")

    async def add_generation(self, user_id: str, gen_type: str, model: str, prompt: str,
                           result_url: Optional[str] = None, settings: Optional[Dict] = None) -> None:
        generation_data = {
            "user_id": user_id,
            "type": gen_type,
            "model": model,
            "prompt": prompt,
            "result_url": result_url,
            "settings": settings or {}
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.url}/rest/v1/generation_history",
                headers=self.headers,
                json=generation_data
            ) as response:
                if not (200 <= response.status < 300):
                    try:
                        error_data = await response.json()
                        print(f"Warning: Generation API returned status {response.status}: {error_data}")
                    except:
                        error_text = await response.text()
                        print(f"Warning: Generation API returned status {response.status}: {error_text}")

    async def get_generation_history(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.url}/rest/v1/generation_history?user_id=eq.{user_id}&order=created_at.desc&limit={limit}",
                headers=self.headers
            ) as response:
                if not (200 <= response.status < 300):
                    try:
                        error_data = await response.json()
                        print(f"Error getting generation history for user {user_id}: {error_data}")
                    except:
                        error_text = await response.text()
                        print(f"Error getting generation history for user {user_id}: {error_text}")
                    return []  # Return empty list on error
                return await response.json()

    async def clear_generation_history(self, user_id: str) -> None:
        async with aiohttp.ClientSession() as session:
            async with session.delete(
                f"{self.url}/rest/v1/generation_history?user_id=eq.{user_id}",
                headers=self.headers
            ) as response:
                if not (200 <= response.status < 300):
                    try:
                        error_data = await response.json()
                        print(f"Warning: Clear generation history API returned status {response.status}: {error_data}")
                    except:
                        error_text = await response.text()
                        print(f"Warning: Clear generation history API returned status {response.status}: {error_text}")

    async def get_balance(self, tg_id: int) -> int:
        try:
            user = await self.get_user(tg_id)
            balance = user.get("coins", 0) if user else 0  # Используем колонку 'coins' вместо 'balance'
            print(f"DEBUG: Retrieved balance for user {tg_id}: {balance}")
            return balance
        except Exception as e:
            print(f"ERROR: Failed to get balance for user {tg_id}: {str(e)}")
            return 0

    async def add_balance(self, tg_id: int, amount: int) -> None:
        try:
            current_balance = await self.get_balance(tg_id)
            new_balance = current_balance + amount
            print(f"DEBUG: Adding {amount} coins to user {tg_id}. Current balance: {current_balance}, New balance: {new_balance}")
            await self.update_user(tg_id, {"coins": new_balance})  # Используем колонку 'coins' вместо 'balance'
            print(f"DEBUG: Successfully updated balance for user {tg_id}")
        except Exception as e:
            print(f"ERROR: Failed to add balance for user {tg_id}: {str(e)}")
            raise

    async def deduct_balance(self, tg_id: int, amount: int) -> bool:
        current_balance = await self.get_balance(tg_id)
        if current_balance >= amount:
            new_balance = current_balance - amount
            await self.update_user(tg_id, {"coins": new_balance})  # Используем колонку 'coins' вместо 'balance'
            return True
        return False



    async def create_or_update_user(self, tg_id: int, username: Optional[str] = None, 
                                  first_name: Optional[str] = None, lang: str = "ru") -> Dict[str, Any]:
        """Создать или обновить пользователя"""
        user = await self.get_user(tg_id)
        if user:
            updates = {}
            if username is not None:
                updates["username"] = username
            if first_name is not None:
                updates["first_name"] = first_name
            if lang is not None:
                updates["lang"] = lang
            if updates:
                await self.update_user(tg_id, updates)
            return user
        else:
            return await self.create_user(tg_id, username, lang)

# Создаем глобальный экземпляр клиента
db = SupabaseClient()
