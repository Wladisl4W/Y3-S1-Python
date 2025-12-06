def solve(filename):
    with open(filename, 'r') as f:
        n, k, v, m = map(int, f.readline().split())
        houses = []
        for _ in range(n):
            pos, weight = map(int, f.readline().split())
            houses.append((pos, weight))
    
    # Сортируем дома по позициям
    houses.sort()
    positions = [h[0] for h in houses]
    weights = [h[1] for h in houses]
    
    # Считаем пакеты для каждого дома
    packages = [(w + v - 1) // v for w in weights]  # округление вверх
    
    # Подсчитываем префиксные суммы для быстрого подсчета количества пакетов на отрезке
    prefix_sum = [0]
    for pkg in packages:
        prefix_sum.append(prefix_sum[-1] + pkg)
    
    n = len(houses)
    max_total = 0
    
    for i in range(n):
        post_pos = positions[i]
        
        # Для кольцевой дороги находим дома в радиусе m от post_pos
        # Это дома x, для которых min(|x - post_pos|, k - |x - post_pos|) <= m
        
        # Это эквивалентно: |x - post_pos| <= m ИЛИ k - |x - post_pos| <= m
        # Второе: |x - post_pos| >= k - m
        # Объединение: k - m <= |x - post_pos| <= m
        
        # Но это возможно только если k - m <= m, т.е. k <= 2m
        # В противном случае получаем два сегмента
        
        total = 0
        
        # Если k <= 2*m, все дома достижимы
        if k <= 2 * m:
            total = prefix_sum[n]
        else:
            # Иначе находим дома в двух диапазонах:
            # 1. [post_pos - m, post_pos + m] без учета кольца (если в пределах [0, k])
            # 2. Обработка кольца
            
            # Используем бинарный поиск для эффективного определения границ
            # Найдем дома в интервале [left, right] с учетом кольца
            left_limit = (post_pos - m) % k
            right_limit = (post_pos + m) % k
            
            if left_limit <= right_limit:
                # Простой диапазон
                left_idx = binary_search_left(positions, left_limit)
                right_idx = binary_search_right(positions, right_limit)
                total = prefix_sum[right_idx] - prefix_sum[left_idx]
            else:
                # Диапазон пересекает 0: [left_limit, k) U [0, right_limit]
                left_part = prefix_sum[n] - prefix_sum[binary_search_left(positions, left_limit)]
                right_part = prefix_sum[binary_search_right(positions, right_limit)]
                total = left_part + right_part
        
        max_total = max(max_total, total)
    
    return max_total

def binary_search_left(arr, x):
    """Возвращает индекс первого элемента >= x"""
    left, right = 0, len(arr)
    while left < right:
        mid = (left + right) // 2
        if arr[mid] >= x:
            right = mid
        else:
            left = mid + 1
    return left

def binary_search_right(arr, x):
    """Возвращает индекс первого элемента > x"""
    left, right = 0, len(arr)
    while left < right:
        mid = (left + right) // 2
        if arr[mid] > x:
            right = mid
        else:
            left = mid + 1
    return left

# Решаем задачу
result_a = solve('ЛР4/27-124a.txt')
result_b = solve('ЛР4/27-124b.txt')

print(f"Ответ: {result_a} {result_b}")



# for s in ['ЛР4/27-124a.txt', 'ЛР4/27-124b.txt']:
#     f = open(s)
#     n, k, v, m = map(int, f.readline().split())
#     a = [0] * k
#     for _ in range(n):
#         z, p = map(int, f.readline().split())
#         a[z % k] = p // v + (p % v > 0)
#     cm = sum(a)
#     if m < k // 2:
#         c = sum(a[:m * 2 + 1])
#         cm = c if a[m] else 0
#         for i in range(1, k):
#             c += a[(i + m * 2) % k] - a[i - 1]
#             if a[(i + m) % k]:
#                 cm = max(cm, c)
#     print(cm)