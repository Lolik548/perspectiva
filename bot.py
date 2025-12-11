import telebot
import json
import os
from datetime import datetime
import re

# --- КОНФИГУРАЦИЯ ---
BOT_TOKEN = '8463264352:AAErGu_qYISoyJC57NxniLat5XJATqHfXK0'
ACCESS_PASSWORD = '12345'
NEWS_FILE = 'news.json'
AUTH_FILE = 'authorized_users.json'
USER_STATES_FILE = 'user_states.json'

bot = telebot.TeleBot(BOT_TOKEN)


# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---

def load_json(filename, default_data):
    """Загружает данные из JSON файла"""
    if not os.path.exists(filename):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(default_data, f, ensure_ascii=False, indent=4)
        return default_data
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except json.JSONDecodeError:
        return default_data


def save_json(filename, data):
    """Сохраняет данные в JSON файл"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


def is_user_authorized(user_id):
    """Проверяет авторизацию пользователя"""
    authorized_users = load_json(AUTH_FILE, [])
    return user_id in authorized_users


def authorize_user(user_id):
    """Авторизует пользователя"""
    authorized_users = load_json(AUTH_FILE, [])
    if user_id not in authorized_users:
        authorized_users.append(user_id)
        save_json(AUTH_FILE, authorized_users)


def get_user_state(user_id):
    """Получает состояние пользователя"""
    states = load_json(USER_STATES_FILE, {})
    return states.get(str(user_id), None)


def set_user_state(user_id, state):
    """Устанавливает состояние пользователя"""
    states = load_json(USER_STATES_FILE, {})
    states[str(user_id)] = state
    save_json(USER_STATES_FILE, states)


def clear_user_state(user_id):
    """Очищает состояние пользователя"""
    states = load_json(USER_STATES_FILE, {})
    if str(user_id) in states:
        del states[str(user_id)]
        save_json(USER_STATES_FILE, states)


# --- ОБРАБОТЧИКИ КОМАНД ---

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    user_id = message.from_user.id

    if is_user_authorized(user_id):
        markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.row('📝 Создать статью', '🔗 Добавить ссылку')
        markup.row('📚 Список статей', '❌ Отмена')

        bot.send_message(
            message.chat.id,
            "👋 *Добро пожаловать!*\n\n"
            "Выберите действие:\n"
            "📝 *Создать статью* - написать статью прямо в боте\n"
            "🔗 *Добавить ссылку* - добавить ссылку на внешнюю статью\n"
            "📚 *Список статей* - посмотреть все статьи\n"
            "❌ *Отмена* - отменить текущее действие",
            parse_mode="Markdown",
            reply_markup=markup
        )
    else:
        bot.send_message(
            message.chat.id,
            "🔒 Для доступа отправьте пароль:"
        )


@bot.message_handler(commands=['cancel'])
def cancel_action(message):
    clear_user_state(message.from_user.id)
    bot.send_message(message.chat.id, "❌ Действие отменено.")
    send_welcome(message)


# --- ОБРАБОТЧИК ТЕКСТОВЫХ СООБЩЕНИЙ ---

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    text = message.text.strip()

    # Проверка авторизации
    if not is_user_authorized(user_id):
        if text == ACCESS_PASSWORD:
            authorize_user(user_id)
            bot.send_message(message.chat.id, "✅ Пароль принят!")
            send_welcome(message)
        else:
            bot.send_message(message.chat.id, "❌ Неверный пароль. Попробуйте снова.")
        return

    # Обработка кнопок главного меню
    if text == '📝 Создать статью':
        start_article_creation(message)
        return
    elif text == '🔗 Добавить ссылку':
        start_link_addition(message)
        return
    elif text == '📚 Список статей':
        show_articles_list(message)
        return
    elif text == '❌ Отмена':
        cancel_action(message)
        return

    # Обработка состояний пользователя
    state = get_user_state(user_id)

    if state:
        if state['action'] == 'create_article':
            handle_article_creation(message, state)
        elif state['action'] == 'add_link':
            handle_link_addition(message, state)
    else:
        bot.send_message(message.chat.id, "Используйте кнопки меню для навигации.")


# --- СОЗДАНИЕ ПОЛНОЙ СТАТЬИ ---

def start_article_creation(message):
    """Начинает процесс создания статьи"""
    set_user_state(message.from_user.id, {
        'action': 'create_article',
        'step': 'title',
        'data': {}
    })

    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row('❌ Отмена')

    bot.send_message(
        message.chat.id,
        "📝 *Создание новой статьи*\n\n"
        "Шаг 1/3: Введите *название* статьи:",
        parse_mode="Markdown",
        reply_markup=markup
    )


def handle_article_creation(message, state):
    """Обрабатывает шаги создания статьи"""
    user_id = message.from_user.id
    text = message.text.strip()

    if state['step'] == 'title':
        state['data']['title'] = text
        state['step'] = 'excerpt'
        set_user_state(user_id, state)

        bot.send_message(
            message.chat.id,
            "✅ Название сохранено!\n\n"
            "Шаг 2/3: Введите *краткое описание* статьи (2-3 предложения):",
            parse_mode="Markdown"
        )

    elif state['step'] == 'excerpt':
        state['data']['excerpt'] = text
        state['step'] = 'content'
        set_user_state(user_id, state)

        bot.send_message(
            message.chat.id,
            "✅ Описание сохранено!\n\n"
            "Шаг 3/3: Введите *полный текст* статьи:\n"
            "(Можете отправить несколько сообщений. Когда закончите, отправьте: *Готово*)",
            parse_mode="Markdown"
        )

    elif state['step'] == 'content':
        if text.lower() == 'готово':
            # Сохраняем статью
            save_article(user_id, state['data'], article_type='full')
            clear_user_state(user_id)
            send_welcome(message)
        else:
            # Добавляем текст к содержимому
            if 'content' not in state['data']:
                state['data']['content'] = text
            else:
                state['data']['content'] += '\n\n' + text
            set_user_state(user_id, state)

            bot.send_message(
                message.chat.id,
                f"✅ Добавлено {len(text)} символов.\n"
                f"Всего: {len(state['data']['content'])} символов.\n\n"
                "Продолжайте писать или отправьте: *Готово*",
                parse_mode="Markdown"
            )


# --- ДОБАВЛЕНИЕ ССЫЛКИ ---

def start_link_addition(message):
    """Начинает процесс добавления ссылки"""
    set_user_state(message.from_user.id, {
        'action': 'add_link',
        'step': 'title',
        'data': {}
    })

    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row('❌ Отмена')

    bot.send_message(
        message.chat.id,
        "🔗 *Добавление ссылки на статью*\n\n"
        "Шаг 1/3: Введите *название* статьи:",
        parse_mode="Markdown",
        reply_markup=markup
    )


def handle_link_addition(message, state):
    """Обрабатывает шаги добавления ссылки"""
    user_id = message.from_user.id
    text = message.text.strip()

    if state['step'] == 'title':
        state['data']['title'] = text
        state['step'] = 'excerpt'
        set_user_state(user_id, state)

        bot.send_message(
            message.chat.id,
            "✅ Название сохранено!\n\n"
            "Шаг 2/3: Введите *краткое описание* статьи:",
            parse_mode="Markdown"
        )

    elif state['step'] == 'excerpt':
        state['data']['excerpt'] = text
        state['step'] = 'url'
        set_user_state(user_id, state)

        bot.send_message(
            message.chat.id,
            "✅ Описание сохранено!\n\n"
            "Шаг 3/3: Отправьте *ссылку* на статью:",
            parse_mode="Markdown"
        )

    elif state['step'] == 'url':
        url_pattern = re.compile(r'https?://[^\s]+')
        if url_pattern.match(text):
            state['data']['url'] = text
            save_article(user_id, state['data'], article_type='link')
            clear_user_state(user_id)
            send_welcome(message)
        else:
            bot.send_message(
                message.chat.id,
                "❌ Это не похоже на ссылку. Попробуйте еще раз:"
            )


# --- СОХРАНЕНИЕ СТАТЬИ ---

def save_article(user_id, data, article_type):
    """Сохраняет статью в базу данных"""
    current_news = load_json(NEWS_FILE, [])

    new_article = {
        'id': len(current_news) + 1,
        'type': article_type,  # 'full' или 'link'
        'title': data['title'],
        'excerpt': data['excerpt'],
        'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    if article_type == 'full':
        new_article['content'] = data['content']
    else:
        new_article['url'] = data['url']

    current_news.insert(0, new_article)
    save_json(NEWS_FILE, current_news)

    bot.send_message(
        user_id,
        f"✅ *Статья успешно опубликована!*\n\n"
        f"📝 Название: {data['title']}\n"
        f"📊 Тип: {'Полная статья' if article_type == 'full' else 'Ссылка'}\n"
        f"📚 Всего статей: {len(current_news)}",
        parse_mode="Markdown"
    )


# --- СПИСОК СТАТЕЙ ---

def show_articles_list(message):
    """Показывает список всех статей"""
    news = load_json(NEWS_FILE, [])

    if not news:
        bot.send_message(message.chat.id, "📚 Пока нет опубликованных статей.")
        return

    response = "📚 *Список статей:*\n\n"
    for i, article in enumerate(news[:10], 1):
        article_type = "📝" if article.get('type') == 'full' else "🔗"
        response += f"{i}. {article_type} {article['title']}\n"
        response += f"   📅 {article['date']}\n\n"

    if len(news) > 10:
        response += f"...и еще {len(news) - 10} статей"

    bot.send_message(message.chat.id, response, parse_mode="Markdown")


# --- ЗАПУСК БОТА ---

if __name__ == '__main__':
    print("🤖 Бот запущен...")
    load_json(NEWS_FILE, [])
    load_json(AUTH_FILE, [])
    load_json(USER_STATES_FILE, {})
    bot.infinity_polling()