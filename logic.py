import sqlite3
from config import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy.crs as ccrs


class DB_Map():
    def __init__(self, database):
        self.database = database
    
    def create_user_table(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS users_cities (
                                user_id INTEGER,
                                city_id TEXT,
                                FOREIGN KEY(city_id) REFERENCES cities(id)
                            )''')
            conn.execute('''CREATE TABLE IF NOT EXISTS user_preferences (
                                user_id INTEGER PRIMARY KEY,
                                marker_color TEXT DEFAULT 'red'
                            )''')
            conn.commit()

    def add_city(self,user_id, city_name ):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM cities WHERE city=?", (city_name,))
            city_data = cursor.fetchone()
            if city_data:
                city_id = city_data[0]  
                conn.execute('INSERT INTO users_cities VALUES (?, ?)', (user_id, city_id))
                conn.commit()
                return 1
            else:
                return 0

            
    def select_cities(self, user_id):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT cities.city 
                            FROM users_cities  
                            JOIN cities ON users_cities.city_id = cities.id
                            WHERE users_cities.user_id = ?''', (user_id,))

            cities = [row[0] for row in cursor.fetchall()]
            return cities


    def get_coordinates(self, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('''SELECT lat, lng
                            FROM cities  
                            WHERE city = ?''', (city_name,))
            coordinates = cursor.fetchone()
            return coordinates
    
    def set_marker_color(self, user_id, color):
        """Устанавливает цвет маркеров для пользователя"""
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('SELECT user_id FROM user_preferences WHERE user_id = ?', (user_id,))
            if cursor.fetchone():
                conn.execute('UPDATE user_preferences SET marker_color = ? WHERE user_id = ?', (color, user_id))
            else:
                conn.execute('INSERT INTO user_preferences VALUES (?, ?)', (user_id, color))
            conn.commit()
    
    def get_marker_color(self, user_id):
        """Получает цвет маркеров для пользователя"""
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('SELECT marker_color FROM user_preferences WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            return result[0] if result else 'red'

    def create_grapf(self, path, cities, user_id=None, marker_color='red'):
        """Создает карту с отмеченными городами"""
        if user_id:
            marker_color = self.get_marker_color(user_id)
        
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())
        
        ax.coastlines()
        ax.gridlines()
        
        color_map = {'red': 'ro', 'blue': 'bo', 'green': 'go', 'yellow': 'yo', 'purple': 'mo', 'cyan': 'co'}
        marker = color_map.get(marker_color, 'ro')
        
        for city_name in cities:
            coords = self.get_coordinates(city_name)
            if coords:
                lat, lng = coords
                ax.plot(lng, lat, marker, markersize=10, transform=ccrs.PlateCarree())
                ax.text(lng, lat + 2, city_name, fontsize=10, ha='center', transform=ccrs.PlateCarree())
        
        plt.savefig(path, dpi=100, bbox_inches='tight')
        plt.close()
        
    def draw_distance(self, city1, city2, path, user_id=None):
        """Рисует расстояние между двумя городами на карте"""
        coords1 = self.get_coordinates(city1)
        coords2 = self.get_coordinates(city2)
        
        if not coords1 or not coords2:
            raise ValueError(f'Один из городов не найден')
        
        lat1, lng1 = coords1
        lat2, lng2 = coords2
        
        marker_color = self.get_marker_color(user_id) if user_id else 'red'
        color_map = {'red': 'ro', 'blue': 'bo', 'green': 'go', 'yellow': 'yo', 'purple': 'mo', 'cyan': 'co'}
        marker = color_map.get(marker_color, 'ro')
        
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())
        
        ax.coastlines()
        ax.gridlines()
        
        # Отмечаем города
        ax.plot(lng1, lat1, marker, markersize=12, transform=ccrs.PlateCarree(), label=city1)
        ax.plot(lng2, lat2, marker, markersize=12, transform=ccrs.PlateCarree(), label=city2)
        
        # Рисуем линию между городами
        ax.plot([lng1, lng2], [lat1, lat2], 'r--', linewidth=2, transform=ccrs.PlateCarree())
        
        # Добавляем подписи
        ax.text(lng1, lat1 + 2, city1, fontsize=10, ha='center', transform=ccrs.PlateCarree())
        ax.text(lng2, lat2 + 2, city2, fontsize=10, ha='center', transform=ccrs.PlateCarree())
        
        # Вычисляем расстояние
        import math
        R = 6371  # Радиус Земли в км
        dlat = math.radians(lat2 - lat1)
        dlng = math.radians(lng2 - lng1)
        a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlng/2)**2
        c = 2 * math.asin(math.sqrt(a))
        distance = R * c
        
        ax.set_title(f'Расстояние между {city1} и {city2}: {distance:.2f} км', fontsize=14)
        ax.legend()
        
        plt.savefig(path, dpi=100, bbox_inches='tight')
        plt.close()


if __name__=="__main__":
    
    m = DB_Map(DATABASE)
    m.create_user_table()
