import random
import math

class TinySanOnboardComputer:
    """
    Бортовой модуль управления космического аппарата TinySan.
    Обеспечивает генерацию переменной и обработку входящих команд.
    """
    def __init__(self):
        self.secret_number = random.randint(1, 50)
        self.game_over = False
        self.telemetry_log = []

    def process_radio_packet(self, packet_str):
        """
        Парсинг и обработка входящего пакета данных.
        Формат пакета: 'GUESS:X'
        """
        if self.game_over:
            return "ANSWER:GAME_ALREADY_FINISHED"
            
        try:
            prefix, value_str = packet_str.split(":")
            if prefix != "GUESS":
                return "ERROR:INVALID_PROTOCOL"
                
            guess = int(value_str)
            self.telemetry_log.append(guess)
            
            if guess == self.secret_number:
                self.game_over = True
                return f"ANSWER:WIN:STEPS_{len(self.telemetry_log)}:SECRET_{self.secret_number}"
            elif guess < self.secret_number:
                return "ANSWER:MORE"
            else:
                return "ANSWER:LESS"
        except (ValueError, KeyError, IndexError):
            return "ERROR:CORRUPTED_PACKET"


class EarthGroundStation:
    """
    Программный комплекс наземной станции управления.
    Расчет параметров передачи по алгоритму бинарного поиска.
    """
    def __init__(self):
        self.low = 1
        self.high = 50
        self.step_counter = 0
        self.max_steps = math.ceil(math.log2(50))

    def get_next_guess(self):
        """Определение следующего значения диапазона поиска"""
        if self.low > self.high:
            return None
        return (self.low + self.high) // 2

    def update_boundaries(self, satellite_response, last_guess):
        """Корректировка границ подмножества на основе ответа телеметрии"""
        self.step_counter += 1
        if "MORE" in satellite_response:
            self.low = last_guess + 1
        elif "LESS" in satellite_response:
            self.high = last_guess - 1


if __name__ == "__main__":
    # Инициализация симуляции контура связи
    satellite = TinySanOnboardComputer()
    ground_station = EarthGroundStation()
    
    print("[INFO] Инициализация бортовых систем TinySan завершена.")
    print(f"[INFO] Запуск автоматического цикла поиска. Лимит итераций: {ground_station.max_steps}")
    
    while not satellite.game_over:
        earth_guess = ground_station.get_next_guess()
        if earth_guess is None:
            print("[ERROR] Сбой алгоритма вычисления границ.")
            break
            
        tx_packet = f"GUESS:{earth_guess}"
        print(f"[TX] Земля -> Спутник: {tx_packet}")
        
        rx_packet = satellite.process_radio_packet(tx_packet)
        print(f"[RX] Спутник -> Земля: {rx_packet}")
        
        if "WIN" in rx_packet:
            print("\n[SUCCESS] Сессия завершена успешно. Целевой результат достигнут.")
            print(f"[DATA] Лог итераций сохранен: {satellite.telemetry_log}")
            break
        else:
            ground_station.update_boundaries(rx_packet, earth_guess)
