from bs4 import BeautifulSoup
from urllib.request import urlopen
from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Alignment, Font
from io import BytesIO
import asyncio
from aiohttp import ClientSession, ClientConnectorError, ClientError, ClientTimeout
from aiohttp.client_exceptions import ConnectionTimeoutError
from asyncio.exceptions import TimeoutError, CancelledError
from time import time, sleep
import logging
from socket import timeout
from urllib.error import HTTPError, URLError
from characteristics import read_characteristics


proector_count = 0

async def write_in_table_proector(session, url, wb, sheet, bad_links = {}):
    print(f'Начало обработки проектора, адрес: {url}')
    headers = {
        'accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/,/*;q=0.8',
        'user-agent': 'Mozilla/5.0'
    }
    try:
        timeout = ClientTimeout(total=60)
        async with session.get(url=url, headers=headers, timeout=timeout) as response:
            response_text = await response.text()
            print("Status:", response.status)
            proector_soup = BeautifulSoup(response_text, 'lxml')
            global proector_count
            proector_count +=1
            sheet_count = (proector_count // 650) + 1
            if proector_count % 650 == 0:
                sheet = wb.create_sheet(f'Проекторы{sheet_count}', sheet_count-1)
                wb.active = ( sheet_count - 1 )
            proector_count_in_sheet = proector_count - (sheet_count - 1) * 650
            sheet = wb[f'Проекторы{sheet_count}']
            print(f"\nЛист: {sheet.title}")
            print(f"Номер проектора: {proector_count}")
            print(f"Адрес проектора: {url}")
            print(f"номер строки: {proector_count_in_sheet+1}")

            # Имя проектора Столбец A
            # ul class="breadcrumb text-center"
            # li class="active">Acer S1213Hne
            ul_element = proector_soup.find('ul', class_="breadcrumb text-center") # ul[class="breadcrumb text-center"]
            proector_name = ul_element.find('li', class_="active").text.strip()
            if 'Проектор' in proector_name:
                proector_name = proector_name[9:]
            print("Имя проектора=", proector_name)
            # Записываем в столбец A:
            sheet[f'A{proector_count_in_sheet+1}'].hyperlink = url  # Устанавливает ссылку на сайт
            sheet[f'A{proector_count_in_sheet+1}'].value = proector_name  # Записывает значение в ячейку
            sheet[f'A{proector_count_in_sheet+1}'].style = 'Hyperlink'  # Применяет стиль гиперссылки
            sheet[f'A{proector_count_in_sheet+1}'].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            
            # Считываем технич. характеристики и запишем в столбец B
            proector_description = read_characteristics(proector_soup)
            sheet[f'B{proector_count_in_sheet+1}'] = proector_description
            sheet[f'B{proector_count_in_sheet+1}'].font = Font(size = "6")
            print("Записали характеристики")
            
            # Фото в div class="col-sm-12 col-md-6 text-center" и запишем в столбец C
            img_bloc = proector_soup.find('div', {'class': [ 'col-sm-12 col-md-6 text-center' ]})
            img_url = img_bloc.a['href']
            print("URL картинки=", img_url)
            try:
                image = urlopen(img_url, timeout=10)
                print(f"Получили ответ от {img_url}")
                with BytesIO() as bufer:
                    bufer = BytesIO(image.read())
                    print("Записали картинку в память")
                    img = Image(bufer)
                    img.anchor = f'C{proector_count_in_sheet+1}'
                    sheet.add_image(img)
                    print(f"Записали картинку в {proector_count_in_sheet+1} строку")
            except:
                logging.error(f'Не удалось получить картинку: {url}, лист {sheet_count}, строка {proector_count_in_sheet+1}')
                sheet[f'D{proector_count_in_sheet+1}'] = 'Не удалось получить картинку'
            
            # Цена
            # button[data-info-title="В корзину"]
            price = proector_soup.find('button', {'data-info-title': "В корзину"}).text
            sheet[f'D{proector_count_in_sheet+1}'] = price
            print("Записали цену")
            
            # Высота строки и выравниваем по верху и слева и перенос строки в столбце A.
            #sheet.row_dimensions[proector_count+1].height = 245
            sheet[f'B{proector_count_in_sheet+1}'].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
            sheet[f'D{proector_count_in_sheet+1}'].alignment = Alignment(horizontal="left", vertical="top")
            sheet.row_dimensions[proector_count_in_sheet+1].height = 245
    except ClientError as e:
        logging.warning(f"Ошибка ClientError при обращении к {url}")
        print(f"Ошибка ClientError, url={url}, лист={sheet.title}, номер коптера={proector_count}")
        print(e)
        bad_links[url] = f"Ошибка ClientError, лист={sheet.title}, номер коптера={proector_count}"
        #await asyncio.sleep(5)
        #await write_in_table_proector(session, url, wb, sheet)
    except TimeoutError:
        logging.warning(f"Ошибка TimeoutError при обращении к {url}, номер проектора: {proector_count}")
        print(f"Ошибка TimeoutError, url={url}, лист={sheet.title}, , номер коптера={proector_count}")
        bad_links[url] = f"Ошибка TimeoutError, лист={sheet.title}, номер коптера={proector_count}"
        sleep(5)
    except ConnectionTimeoutError:
        logging.warning(f"Ошибка ConnectionTimeoutError при обращении к {url}, номер проектора: {proector_count}")
        print(f"Ошибка ConnectionTimeoutError, url={url}, лист={sheet.title}, номер коптера={proector_count}")
        bad_links[url] = f"Ошибка ConnectionTimeoutError, лист={sheet.title}, номер коптера={proector_count}"
    except CancelledError:
        logging.warning(f"Ошибка CancelledError при обращении к {url}, номер проектора: {proector_count}")
        print(f"Ошибка CancelledError, url={url}, лист={sheet.title}, номер коптера={proector_count}")
        bad_links[url] = f"Ошибка CancelledError, лист={sheet.title}, номер коптера={proector_count}"
    except ConnectionResetError:
        logging.warning(f"Ошибка ConnectionResetError при обращении к {url}, номер проектора: {proector_count}")
        print(f"Ошибка ConnectionResetError, url={url}, лист={sheet.title}, номер коптера={proector_count}")
        bad_links[url] = f"Ошибка ConnectionResetError, лист={sheet.title}, номер коптера={proector_count}"
    except AttributeError:
        logging.warning(f"Ошибка AttributeError при обращении к {url}, номер проектора: {proector_count}")
        print(f"Ошибка AttributeError, url={url}, лист={sheet.title}, номер коптера={proector_count}")
        bad_links[url] = f"Ошибка AttributeError, лист={sheet.title}, номер коптера={proector_count}"

        
async def main():
    start_time = time()
    logging.basicConfig(filename = "log.log", format='%(asctime)s - %(levelname)s - %(message)s')
    logging.info(f"\nНачало тестирования в {time()}")
    sheet_count = 0
    
    # Открываем таблицу и записываем в неё заголовок
    try:
        wb = load_workbook('proector.xlsx')
        print("Список листов:", wb.sheetnames)
        for sheet_name in wb.sheetnames:
            #sheet = wb.worksheets[i]
            sheet = wb[sheet_name]
            print("sheet=", sheet)
            if sheet.title == 'Проекторы1':
                sheet.delete_cols(1, 5)
                sheet._images = []
            else:
                wb.remove(sheet) 
        print("Список листов:", wb.sheetnames)
        print("Файл proector.xlsx есть, очистили.")
    except:
        print("Нет файла proector.xlsx")
        wb = Workbook()
        sheet = wb.active
        sheet.title = "Проекторы1"
    sheet = wb['Проекторы1']
    print(sheet.title)
    # Заголовок
    sheet['A1'] = "Модель"
    sheet['B1'] = "Описание"
    sheet['C1'] = "Картинка"
    sheet['D1'] = "Цена"
    while True:
        try:
            main_page = urlopen('https://elisys.ru/index.php?route=product/category&path=64_59&limit=100')
            break
        except:
            print("Через 5 секунд повторная попытка получить ответ с главной страницы")
            sleep(5)
    main_soup = BeautifulSoup(main_page.read(), 'lxml')
    print("Прочитали главную страницу")

    # Количество страниц ul[class="pagination"] -> последний li -> последние цифры в a href
    li_lst = main_soup.find('ul', class_="pagination").find_all('li')
    pages_count = int(li_lst[-1].a['href'].split("page=")[-1])
    
    # Создадим список page_url_lst из url на страницы:
    page_url_lst = ['https://elisys.ru/index.php?route=product/category&path=64_59&limit=100']
    for i in range(2, pages_count+1):
        page_url_lst.append(f'https://elisys.ru/index.php?route=product/category&path=64_59&limit=100&page={i}')
    
    page_count = 0
    bad_links = {}
    # Асинхронное считывание проекторов со страницы:
    async with ClientSession() as session:
        # Цикл по страницам:
        for page_url in page_url_lst:
            while True:
                try:
                    page = urlopen(page_url)
                    break
                except:
                    print("Через 5 секунд повторная попытка получить ответ с страницы")
                    sleep(5)
            page_soup = BeautifulSoup(page.read(), 'lxml')
            page_count +=1
            print("_________________________________________")
            print("Номер страницы=", page_count)
            # Ссылки links на проекторы div class="product-layout product-grid"
            links = page_soup.find_all('div', class_ = 'product-layout product-grid')
            #links = ['https://elisys.ru/index.php?route=product/product&path=64_59&product_id=5947&limit=100']
            #tasks = [write_in_table_proector(session, link, wb, sheet, bad_links) for link in links]
            tasks = [write_in_table_proector(session, link.a['href'], wb, sheet, bad_links) for link in links]
            await asyncio.gather(*tasks)
    
    # Плохие ссылки:
    pprint(bad_links)
    
    # Изменим ширину столбцов и сохраняем таблицу
    for i in range(len(wb.sheetnames)):
        sheet = wb.worksheets[i] 
        sheet.column_dimensions['A'].width = 25
        sheet.column_dimensions['B'].width = 45
        sheet.column_dimensions["C"].width = 36
        max_length = max(len(str(cell.value)) for cell in sheet['D'])
        sheet.column_dimensions['D'].width = max_length


    wb.save('proector.xlsx')
    end_time = time()
    minutes = int(round(end_time - start_time, 0)) // 60
    seconds = int(round(end_time - start_time, 0)) % 60
    print(f"Время, потраченное на выполнение программы: {minutes} минут и {seconds} секунд")

if __name__ == '__main__':
    asyncio.run(main())
