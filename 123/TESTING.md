# Testing Guide for AI Media Hub Bot

This guide will help you test all the features of the AI Media Hub Telegram bot.

## Pre-Testing Checklist

- [ ] Bot token configured in `.env`
- [ ] All API keys set correctly
- [ ] Database migration completed successfully
- [ ] Python dependencies installed
- [ ] Bot is running (`python main.py`)

## Test Scenarios

### 1. Initial Setup and Language Selection

**Test Case 1.1: First-time user**
1. Send `/start` to the bot
2. Expected: Language selection prompt appears
3. Choose 🇷🇺 Русский
4. Expected: Welcome message in Russian with main menu

**Test Case 1.2: Returning user**
1. Send `/start` again
2. Expected: Welcome message appears immediately in previously selected language
3. No language selection prompt

**Test Case 1.3: Language switching**
1. Go to Profile (👤 Личный кабинет)
2. Click "🌐 Сменить язык"
3. Choose 🇬🇧 English
4. Expected: All interface switches to English

### 2. Text Generation Module

**Test Case 2.1: Model selection**
1. Click "💬 Текст"
2. Click "⚙️ Настройки"
3. Click "🤖 Выбор модели"
4. Select "GPT-4o"
5. Expected: Confirmation message "✅ Модель GPT-4o выбрана!"

**Test Case 2.2: Role selection**
1. In text settings, click "👨‍💼 AI-специалисты"
2. Select "💻 Программист"
3. Expected: Confirmation message
4. Return to settings, verify role is set

**Test Case 2.3: Start dialog**
1. Click "🧠 Новый диалог"
2. Expected: Dialog start message with finish button
3. Send a message: "Привет, как дела?"
4. Expected: AI responds with thinking indicator first
5. Expected: Response appears in character of selected role

**Test Case 2.4: Continue dialog**
1. Send follow-up message: "Расскажи подробнее"
2. Expected: AI maintains context from previous message
3. Response is relevant to conversation

**Test Case 2.5: Finish dialog**
1. Click "⏹ Завершить диалог" button
2. Expected: Return to text menu
3. Start new dialog
4. Send message
5. Expected: No context from previous dialog

**Test Case 2.6: Role affects responses**
1. Set role to "🧠 Психолог"
2. Start dialog and ask: "Как справиться со стрессом?"
3. Expected: Response in style of psychologist
4. Change role to "💻 Программист"
5. Ask same question
6. Expected: Different style of response

### 3. Image Generation Module

**Test Case 3.1: Model selection**
1. Click "🖼 Изображения"
2. Go to settings
3. Select "Flux Pro" model
4. Expected: Confirmation message

**Test Case 3.2: Style selection**
1. In image settings, click "🧭 Стиль"
2. Choose "🌈 Аниме"
3. Expected: Style saved
4. Try "❌ Без стиля" option
5. Expected: Style disabled message

**Test Case 3.3: Generate image**
1. Click "🎨 Сгенерировать"
2. Enter prompt: "кот в космосе с гитарой"
3. Expected: Progress bar appears with colored blocks
4. Expected: Progress updates every 1-2 seconds
5. Expected: Colors change (red → yellow → green)
6. Expected: "✅ Готово! Результат ниже 👇" message
7. Expected: Image details shown (model, style)

**Test Case 3.4: Progress bar animation**
1. Start image generation
2. Observe progress bar:
   - Should show: ⬜⬜⬜⬜⬜⬜⬜⬜⬜ 0%
   - Then: 🟥⬜⬜⬜⬜⬜⬜⬜⬜ 4%
   - Then: 🟥🟥⬜⬜⬜⬜⬜⬜⬜ 9%
   - Continues with yellow blocks
   - Ends with green blocks
3. Expected: Smooth animation, no errors

**Test Case 3.5: Generation actions**
1. After generation completes
2. Try "🔁 Повторить" button
3. Expected: Same prompt regenerated
4. Try "💾 Сохранить" button
5. Expected: Confirmation message

### 4. Video Generation Module

**Test Case 4.1: Configure settings**
1. Click "🎬 Видео"
2. Go to settings
3. Set model to "Sora"
4. Set length to "10 сек"
5. Set quality to "HD (720p)"
6. Expected: All settings saved

**Test Case 4.2: Generate video**
1. Click generate
2. Enter: "девушка идёт по неоновому Токио"
3. Expected: Progress bar appears
4. Expected: Video generation completes
5. Expected: Details shown (model, length, quality)

**Test Case 4.3: Different length options**
1. Try generating with 5 seconds
2. Try with 20 seconds
3. Expected: Settings affect generation

### 5. Music Generation Module

**Test Case 5.1: Configure music**
1. Click "🎵 Музыка"
2. Settings → Model → "Suno"
3. Settings → Genre → "🎹 Лоуфай"
4. Settings → Length → "30 сек"
5. Expected: All settings saved

**Test Case 5.2: Generate music**
1. Click generate
2. Enter: "мелодия для видео о закате"
3. Expected: Progress bar shows
4. Expected: Music generation completes
5. Expected: Genre and length shown

**Test Case 5.3: No genre option**
1. Go to genre selection
2. Click "❌ Без жанра"
3. Generate music
4. Expected: Works without genre

### 6. Profile and History

**Test Case 6.1: View profile**
1. Click "👤 Личный кабинет"
2. Expected: Shows:
   - Telegram ID
   - Current language
   - Selected models for all categories

**Test Case 6.2: Generation history**
1. Click "🧾 История генераций"
2. Expected: Shows list of recent generations
3. Expected: Shows type icons (💬🖼🎬🎵)
4. Expected: Shows truncated prompts

**Test Case 6.3: Clear history**
1. In history section
2. Click "🗑️ Очистить историю"
3. Expected: Confirmation message
4. Check history again
5. Expected: Empty history message

**Test Case 6.4: History tracking**
1. Generate image
2. Generate video
3. Generate music
4. Check history
5. Expected: All 3 generations listed in order

### 7. Navigation and UI

**Test Case 7.1: Back buttons**
1. Navigate deep into menus (Text → Settings → Model)
2. Click "⬅️ Назад" multiple times
3. Expected: Returns through menu hierarchy correctly

**Test Case 7.2: Menu persistence**
1. Generate something
2. Click "⬅️ Назад"
3. Expected: Returns to correct parent menu
4. Settings are preserved

**Test Case 7.3: State management**
1. Start text dialog
2. Click main menu
3. Go to image generation
4. Return to text
5. Expected: Dialog state handled correctly

### 8. Error Handling

**Test Case 8.1: Invalid inputs**
1. Try sending empty message in dialog
2. Try very long prompts (>500 characters)
3. Expected: Graceful handling

**Test Case 8.2: API failures**
1. Simulate API timeout
2. Expected: Error message in user's language
3. Expected: User can continue using bot

**Test Case 8.3: Interrupted generation**
1. Start generation
2. Send another command during progress
3. Expected: Progress completes or handles gracefully

### 9. Multi-language Testing

**Test Case 9.1: Russian interface**
1. Set language to Russian
2. Test all menus
3. Expected: All text in Russian
4. Expected: Buttons, messages, errors all localized

**Test Case 9.2: English interface**
1. Set language to English
2. Test all menus
3. Expected: All text in English
4. Expected: Consistent translation throughout

**Test Case 9.3: Language persistence**
1. Set language to English
2. Send /start again
3. Expected: Stays in English
4. Stop and restart bot
5. Expected: Language preference remembered

### 10. Database Integration

**Test Case 10.1: User creation**
1. Fresh user sends /start
2. Check Supabase users table
3. Expected: New user record created
4. Expected: Default settings applied

**Test Case 10.2: Settings persistence**
1. Change model in text settings
2. Exit bot
3. Restart bot and check
4. Expected: Setting preserved

**Test Case 10.3: Dialog history**
1. Have text conversation (5+ messages)
2. Check dialog_history table
3. Expected: All messages stored
4. Expected: Correct roles (user/assistant)

**Test Case 10.4: Generation tracking**
1. Generate image, video, music
2. Check generation_history table
3. Expected: All generations recorded
4. Expected: Correct metadata (model, settings)

## Performance Testing

**Test Case P.1: Response time**
- Text response: Should feel instant (< 2s thinking time)
- Image generation: 8-15 seconds
- Video generation: 15-25 seconds
- Music generation: 10-20 seconds

**Test Case P.2: Progress bar accuracy**
- Progress bar should update smoothly
- Should complete before or with generation
- No hanging at 96%

**Test Case P.3: Multiple users**
- Test with 2-3 users simultaneously
- Expected: No conflicts, isolated data

## Bug Reporting Template

If you find a bug, report it with:

```
**Bug Title**: Brief description

**Steps to Reproduce**:
1. Go to...
2. Click on...
3. Enter...

**Expected Behavior**: What should happen

**Actual Behavior**: What actually happened

**Environment**:
- Language: RU/EN
- Module: Text/Image/Video/Music
- Bot version: Check main.py

**Screenshots**: If applicable
```

## Test Completion Checklist

- [ ] All language features work
- [ ] All generation modules functional
- [ ] Progress bars animate correctly
- [ ] Settings persist across sessions
- [ ] History tracking works
- [ ] Error messages display correctly
- [ ] Navigation flows logically
- [ ] Database stores data correctly
- [ ] Multi-user support verified
- [ ] Both languages fully functional

## Known Limitations

1. **API Placeholders**: KIE API functions currently return placeholder URLs (will be replaced with actual API calls)
2. **File Downloads**: Media files are not actually downloaded (URLs are shown instead)
3. **Rate Limiting**: No rate limiting implemented yet
4. **Admin Features**: No admin panel or statistics dashboard

## Next Testing Phase

Once basic testing passes:

1. Load testing with multiple simultaneous users
2. Extended session testing (keeping dialog open for hours)
3. Edge case testing (special characters, emoji, etc.)
4. Security testing (SQL injection, XSS, etc.)
5. Integration testing with real APIs

---

Happy testing! Report any issues you find. 🧪
