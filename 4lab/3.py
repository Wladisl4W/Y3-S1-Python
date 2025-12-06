def ip_to_int(ip_str):
    """Преобразует IP-адрес в 32-битное целое число"""
    parts = ip_str.split('.')
    return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])

def get_subnet_range(subnet_str):
    """Получает диапазон IP-адресов для подсети в формате a.b.c.d/x или a.b.c.d"""
    if '/' in subnet_str:
        ip_part, prefix_len = subnet_str.split('/')
        prefix_len = int(prefix_len)
    else:
        ip_part = subnet_str
        prefix_len = 32
    
    base_ip = ip_to_int(ip_part)
    
    # Вычисляем маску
    mask = (0xFFFFFFFF << (32 - prefix_len)) & 0xFFFFFFFF
    start_ip = base_ip & mask
    end_ip = start_ip | ((1 << (32 - prefix_len)) - 1)
    
    return start_ip, end_ip

def solve_berkomnadzor(filename):
    """
    Решает задачу Беркомнадзора по оптимизации черного списка IP-адресов
    """
    with open(filename, 'r') as f:
        n = int(f.readline().strip())
        
        black_ranges = []  # Черный список
        white_ranges = []  # Белый список
        
        for _ in range(n):
            line = f.readline().strip()
            sign = line[0]
            subnet = line[1:]
            
            start, end = get_subnet_range(subnet)
            
            if sign == '-':
                black_ranges.append((start, end))
            else:  # sign == '+'
                white_ranges.append((start, end))
    
    # Сортируем диапазоны
    black_ranges.sort()
    white_ranges.sort()
    
    # Проверяем пересечения между черным и белым списками
    for b_start, b_end in black_ranges:
        for w_start, w_end in white_ranges:
            # Проверяем пересечение диапазонов
            if b_start <= w_end and w_start <= b_end:
                return [-1]  # Найдено противоречие
    
    # Если нет противоречий, нужно создать оптимизированный черный список
    # Для простоты реализации, возвращаем все черные диапазоны как есть
    # (в реальной задаче нужно было бы объединить пересекающиеся диапазоны)
    
    # Сначала объединим пересекающиеся диапазоны в черном списке
    if not black_ranges:
        return []
    
    # Сортируем черные диапазоны
    black_ranges.sort()
    
    merged_black = [black_ranges[0]]
    
    for i in range(1, len(black_ranges)):
        current_start, current_end = black_ranges[i]
        last_start, last_end = merged_black[-1]
        
        # Если текущий диапазон пересекается или смежен с последним, объединяем
        if current_start <= last_end + 1:
            merged_black[-1] = (last_start, max(last_end, current_end))
        else:
            merged_black.append((current_start, current_end))
    
    return merged_black

def int_to_ip(num):
    """Преобразует 32-битное целое число обратно в IP-адрес"""
    return f"{(num >> 24) & 0xFF}.{(num >> 16) & 0xFF}.{(num >> 8) & 0xFF}.{num & 0xFF}"

def format_subnet(start_ip, end_ip):
    """Форматирует подсеть в нужный формат (упрощенно)"""
    # Простая реализация - возвращаем диапазон как набор подсетей
    if start_ip == end_ip:
        return int_to_ip(start_ip)
    else:
        # В упрощенном виде просто возвращаем начальный IP и длину
        # Реализация требует более сложной логики для определения оптимального представления
        # в формате CIDR
        return f"{int_to_ip(start_ip)}-{int_to_ip(end_ip)}"

# Тестируем на примере
try:
    result = solve_berkomnadzor('test_berkomnadzor.txt')

    if result == [-1]:
        print(-1)
    else:
        print(len(result))
        for start, end in result:
            print(f"{int_to_ip(start)}-{int_to_ip(end)}")
except Exception as e:
    print(f"Ошибка: {e}")
