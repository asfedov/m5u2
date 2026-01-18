import telebot
from config import *
from logic import *
import os
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def handle_start(message):
    bot.send_message(message.chat.id, "Привет! Я бот, который может показывать города на карте. Напиши /help для списка команд.")

@bot.message_handler(commands=['help'])
def handle_help(message):
    help_text = """Доступные команды:
/start - начать работу с ботом
/help - получить список команд
/show_city <название> - показать город на карте
/remember_city <название> - сохранить город в избранное
/show_my_cities - показать все сохраненные города
/distance <город1> <город2> - показать расстояние между городами
/set_color <цвет> - установить цвет маркеров (red, blue, green, yellow, purple, cyan)
/get_color - показать текущий цвет маркеров"""
    bot.send_message(message.chat.id, help_text)


@bot.message_handler(commands=['show_city'])
def handle_show_city(message):
    try:
        city_name = ' '.join(message.text.split()[1:])
        coords = manager.get_coordinates(city_name)
        if coords:
            path = f'city_{message.chat.id}.png'
            manager.create_grapf(path, [city_name], user_id=message.chat.id)
            with open(path, 'rb') as photo:
                bot.send_photo(message.chat.id, photo)

            os.remove(path)
            bot.send_message(message.chat.id, f'Город {city_name} на карте.')
        else:
            bot.send_message(message.chat.id, f'Город {city_name} не найден!')
    except Exception as e:
        bot.send_message(message.chat.id, f'Ошибка: {str(e)}')


@bot.message_handler(commands=['remember_city'])
def handle_remember_city(message):
    user_id = message.chat.id
    city_name = message.text.split()[-1]
    if manager.add_city(user_id, city_name):
        bot.send_message(message.chat.id, f'Город {city_name} успешно сохранен!')
    else:
        bot.send_message(message.chat.id, 'Такого города я не знаю. Убедись, что он написан на английском!')

@bot.message_handler(commands=['distance'])
def handle_distance(message):
    try:
        parts = message.text.split()
        if len(parts) < 3:
            bot.send_message(message.chat.id, 'Используй: /distance <город1> <город2>')
            return
        city1 = parts[1]
        city2 = parts[2]
        path = f'distance_{message.chat.id}.png'
        manager.draw_distance(city1, city2, path, user_id=message.chat.id)
        with open(path, 'rb') as photo:
            bot.send_photo(message.chat.id, photo)
        import os
        os.remove(path)
    except Exception as e:
        bot.send_message(message.chat.id, f'Ошибка: {str(e)}')

@bot.message_handler(commands=['show_my_cities'])
def handle_show_visited_cities(message):
    try:
        cities = manager.select_cities(message.chat.id)
        if cities:
            path = f'cities_{message.chat.id}.png'
            manager.create_grapf(path, cities, user_id=message.chat.id)
            with open(path, 'rb') as photo:
                bot.send_photo(message.chat.id, photo)
            import os
            os.remove(path)
            cities_list = ', '.join(cities)
            bot.send_message(message.chat.id, f'Ваши города: {cities_list}')
        else:
            bot.send_message(message.chat.id, 'У вас нет сохраненных городов. Добавьте хотя бы один!')
    except Exception as e:
        bot.send_message(message.chat.id, f'Ошибка: {str(e)}')

@bot.message_handler(commands=['set_color'])
def handle_set_color(message):
    try:
        parts = message.text.split()
        if len(parts) < 2:
            colors = 'red, blue, green, yellow, purple, cyan'
            bot.send_message(message.chat.id, f'Используй: /set_color <цвет>\nДоступные цвета: {colors}')
            return
        color = parts[1].lower()
        available_colors = ['red', 'blue', 'green', 'yellow', 'purple', 'cyan']
        if color in available_colors:
            manager.set_marker_color(message.chat.id, color)
            bot.send_message(message.chat.id, f'✅ Цвет маркеров изменен на {color}')
        else:
            colors = ', '.join(available_colors)
            bot.send_message(message.chat.id, f'❌ Неизвестный цвет. Доступные: {colors}')
    except Exception as e:
        bot.send_message(message.chat.id, f'Ошибка: {str(e)}')

@bot.message_handler(commands=['get_color'])
def handle_get_color(message):
    try:
        color = manager.get_marker_color(message.chat.id)
        bot.send_message(message.chat.id, f'Ваш текущий цвет маркеров: {color}')
    except Exception as e:
        bot.send_message(message.chat.id, f'Ошибка: {str(e)}')

if __name__=="__main__":
    manager = DB_Map(DATABASE)
    manager.create_user_table()
    bot.polling()
