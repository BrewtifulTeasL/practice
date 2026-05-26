def parse_line(line, my_format):
    line = line.replace('- -', '--')
    
    # разбив строки по пробелам
    words = line.split()
    # print(words)
    
    # if len(words) < 10:
    #     return None
    
    ip_index = my_format['ip']
    path_index = my_format['path']
    status_index = my_format['status']
    size_index = my_format['size']
    
    ip = words[ip_index]
    path = words[path_index]
    status = words[status_index]
    size = int(words[size_index])
    
    return [ip, path, status, size]

def logs_file(filename, my_format):

    ip_counts = {}
    status_counts = {}
    path_counts = {}
    
    total_size = 0
    total_request = 0

    with open(filename, 'r', encoding='utf-8') as file:
        for line in file:
            
            result = parse_line(line, my_format)
            
            # if result == None:
            #     continue
            
            ip = result[0]
            path = result[1]
            status = result[2]
            size = result[3]

            # Увеличиваем общие счетчики
            total_request += 1
            total_size += size

            # считаем ip
            if ip in ip_counts:
                ip_counts[ip] += 1
            else:
                ip_counts[ip] = 1

            # статусы
            if status in status_counts:
                status_counts[status] += 1
            else:
                status_counts[status] = 1

            # пути
            if path in path_counts:
                path_counts[path] += 1
            else:
                path_counts[path] = 1

    if total_request == 0:
        print("В файле нет подходящих логов.")
        return
    
    ips_list = []
    status_list = []
    paths_list =[]

    # список парами кол-во, значение
    for ip in ip_counts:
        count = ip_counts[ip]
        ips_list.append((count, ip))

    for status in status_counts:
        count = status_counts[status]
        status_list.append((count, status))

    for path in path_counts:
        count = path_counts[path]
        paths_list.append((count, path))

    ips_list.sort(reverse=True)
    status_list.sort(reverse=True)
    paths_list.sort(reverse=True)


    print("1) Топ-5 IP-адресов:")
    for item in ips_list[:5]:
        count = item[0]
        ip = item[1]
        percent = (count / total_request) * 100
        print(f"{ip} - {count} запросов ({round(percent, 1)}%)")

    print("\n2) Статус-коды (сводка):")
    for item in status_list:
        count = item[0]
        status = item[1]
        percent = (count / total_request) * 100
        print(f"{status} - {count} запроса/ов ({round(percent, 1)}%)")
        
    # print(paths_list)
    print("\n3) Самые популярные пути (Топ 3):")
    for item in paths_list[:3]:
        count = item[0]
        path = item[1]
        print(f"{path} - {count} запросов")
        
    
    print(f"\n4) Общий размер ответа: {total_size} байт")

# формат, какими по счету идут нужные данные
my_format = {
    'ip': 0,
    'path': 5,
    'status': 7,
    'size': 8
}

logs_file('logs.txt', my_format)