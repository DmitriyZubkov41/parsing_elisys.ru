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
from time import time, sleep, ctime
import logging
from socket import timeout
from urllib.error import HTTPError, URLError
import traceback
from characteristics import read_characteristics

async def write_in_table_proector(session, url, proectors_data, bad_links = {}):
    print(f'Начало обработки проектора, адрес: {url}')
    headers = {
        'accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/,/*;q=0.8',
        'user-agent': 'Mozilla/5.0'
    }
    try:
        timeout = ClientTimeout(total=60)
        async with session.get(url=url, headers=headers, timeout=timeout) as response:
            response_text = await response.text()
            proector_soup = BeautifulSoup(response_text, 'lxml')
            # Считываем данные со страницы проектора:
            print(f"\nПроектор:")
            print(f"Адрес проектора: {url}")
                              
            # Имя проектора
            # ul[class="breadcrumb text-center"]
            # li class="active"
            ul_element = proector_soup.find('ul', class_="breadcrumb text-center")
            proector_name = ul_element.find('li', class_="active").text.strip()
            if 'Проектор' in proector_name:
                proector_name = proector_name[9:]
            print("Имя проектора=", proector_name)
   
            # Считываем технич. характеристики и запишем в столбец B
            proector_description = read_characteristics(proector_soup)
            print("Записали характеристики")
        
            # Фото в div class="col-sm-12 col-md-6 text-center" и запишем в столбец C
            img_bloc = proector_soup.find('div', {'class': [ 'col-sm-12 col-md-6 text-center' ]})
            img_url = img_bloc.a['href']
            print("URL картинки=", img_url)
            try:
                async with session.get(img_url) as image:
                    print(f"Получили ответ от {img_url}")
                    with BytesIO() as bufer:
                        bufer = BytesIO(await image.read())
                        print("Записали картинку в память")
                        img = Image(bufer)
            except:
                logging.error(f'Не удалось получить картинку: {url}')
                print(f'Не удалось получить картинку: {url}')
                img = 'Не удалось прочитать картинку'
            
            # Цена
            # button[data-info-title="В корзину"]
            price = proector_soup.find('button', {'data-info-title': "В корзину"}).text
            print("Записали цену")

            proectors_data.append(
                {
                 'name': proector_name,
                 'url': url,
                 'parametres': proector_description,
                 'image': img,
                 'price': price
                }
            )
    except ClientError:
        logging.warning(f"Ошибка ClientError при обращении к {url}")
        print(f"Ошибка ClientError, url={url}")
        bad_links[url] = f"Ошибка ClientError"
        proectors_data.append(
                {
                 'name': url,
                 'url': url,
                 'parametres': 'Ошибка ClientError',
                 'image': '',
                 'price': ''
                }
            )
    except TimeoutError:
        logging.warning(f"Ошибка TimeoutError при обращении к {url}")
        print(f"Ошибка TimeoutError, url={url}")
        bad_links[url] = f"Ошибка TimeoutError"
        proectors_data.append(
                {
                 'name': url,
                 'url': url,
                 'parametres': 'Ошибка TimeoutError',
                 'image': '',
                 'price': ''
                }
            )
    except CancelledError:
        logging.warning(f"Ошибка CancelledError при обращении к {url}")
        print(f"Ошибка CancelledError, url={url}")
        bad_links[url] = f"Ошибка CancelledError"
        proectors_data.append(
                {
                 'name': url,
                 'url': url,
                 'parametres': 'Ошибка CancelledError',
                 'image': '',
                 'price': ''
                }
            )
    except ConnectionTimeoutError:
        logging.warning(f"Ошибка ConnectionTimeoutError при обращении к {url}")
        print(f"Ошибка ConnectionTimeoutError, url={url}")
        bad_links[url] = f"Ошибка ConnectionTimeoutError"
    except ConnectionResetError:
        logging.warning(f"Ошибка ConnectionResetError при обращении к {url}")
        print(f"Ошибка ConnectionResetError, url={url}")
        bad_links[url] = f"Ошибка ConnectionResetError"
    except AttributeError:
        logging.warning(f"Ошибка AttributeError при обращении к {url}")
        print(f"Ошибка AttributeError, url={url}")
        bad_links[url] = f"Ошибка AttributeError"
        proectors_data.append(
                {
                 'name': url,
                 'url': url,
                 'parametres': f'Ошибка AttributeError\n{traceback.format_exc()}',
                 'image': '',
                 'price': ''
                }
            )

            
async def main():
    start_time = time()
    logging.basicConfig(filename = "log.log", format='%(asctime)s -- %(levelname)s -- %(message)s')
    logging.info(f"\n________________\n{ctime(start_time)} : начало тестирования")
    
    while True:
        try:
            main_page = urlopen('https://elisys.ru/index.php?route=product/category&path=64_59&limit=100')
            break
        except:
            print("Через 5 секунд повторная попытка получить ответ с главной страницы")
            sleep(5)
    main_soup = BeautifulSoup(main_page.read(), 'lxml')
    print("Прочитали главную страницу")

    # Количество страниц:
    # ul[class="pagination"] -> последний li -> последние цифры в a href
    li_lst = main_soup.find('ul', class_="pagination").find_all('li')
    pages_count = int(li_lst[-1].a['href'].split("page=")[-1])
    
    # Создадим список page_url_lst из url на страницы:
    page_url_lst = ['https://elisys.ru/index.php?route=product/category&path=64_59&limit=100']
    for i in range(2, pages_count+1):
        page_url_lst.append(f'https://elisys.ru/index.php?route=product/category&path=64_59&limit=100&page={i}')
    
    page_count = 0
    bad_links = {}
    proectors_data = []
    # Асинхронное считывание проекторов со страницы:
    async with ClientSession() as session:
        # Цикл по страницам:
        for page_url in page_url_lst:
            while True:
                try:
                    page = urlopen(page_url)
                    break
                except:
                    print("Через 5 секунд повторная попытка получить ответ с страницы проектора")
                    sleep(5)
            page_soup = BeautifulSoup(page.read(), 'lxml')
            page_count +=1
            print("_________________________________________")
            print("Номер страницы=", page_count)
            # Ссылки links на проекторы div class="product-layout product-grid"
            links = page_soup.find_all('div', class_ = 'product-layout product-grid')
            #link = 'https://elisys.ru/index.php?route=product/product&path=64_59&product_id=7436&limit=100'
            #tasks = [write_in_table_proector(session, link, proectors_data)]
            tasks = [write_in_table_proector(session, link.a['href'], proectors_data, bad_links) for link in links]
            await asyncio.gather(*tasks)
    
    # Плохие ссылки:
    print("________________bad_links:______________")
    for key, val in bad_links.items(): 
        print(f'{key}: {val}')
    
    # Записываем данные в таблицу:
    # Открываем таблицу и записываем в неё заголовок
    try:
        wb = load_workbook('proector.xlsx')
        sheet = wb['Проекторы']
        sheet._images = []
        sheet.delete_cols(1, 5)
        print("Файл proector.xlsx есть, очистили.")
    except:
        print("Нет файла proector.xlsx")
        wb = Workbook()
        sheet = wb.active
        sheet.title = "Проекторы"

    # Заголовок
    sheet['A1'] = "Модель"
    sheet['B1'] = "Описание"
    sheet['C1'] = "Картинка"
    sheet['D1'] = "Цена"
    row_index = 1
    for proector in proectors_data:
        row_index +=1
        # Записываем в столбец A:
        sheet[f'A{row_index}'].hyperlink = proector['url'] 
        sheet[f'A{row_index}'].value = proector['name']  
        sheet[f'A{row_index}'].style = 'Hyperlink'  # Применяет стиль гиперссылк
        #print(f"Записали в таблицу имя проектора {proector['name']}")

        sheet[f'B{row_index}'] = proector['parametres']
        sheet[f'B{row_index}'].font = Font(size = "6")
        #print("Характеристики")

        if not isinstance(proector['image'], str):
            sheet.add_image(proector['image'], f'C{row_index}')
        else:
            sheet[f'C{row_index}'] = proector['image']
        #print(f"Записали картинку в {row_index} строку")

        sheet[f'D{row_index}'] = proector['price']
        #print("Записали цену")

        # Высота строки и выравниваем по верху и слева и перенос строки в столбце A.
        sheet.row_dimensions[row_index].height = 245
        sheet[f'A{row_index}'].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        sheet[f'B{row_index}'].alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        sheet[f'D{row_index}'].alignment = Alignment(horizontal="left", vertical="top")
    
    # Изменим ширину столбцов и сохраняем таблицу
    sheet.column_dimensions['A'].width = 23
    sheet.column_dimensions['B'].width = 40
    sheet.column_dimensions["C"].width = 47
    max_length = max(len(str(cell.value)) for cell in sheet['D'])
    sheet.column_dimensions['D'].width = max_length
    wb.save('proector.xlsx')
    end_time = time()
    minutes = int(round(end_time - start_time, 0)) // 60
    seconds = int(round(end_time - start_time, 0)) % 60
    print(f"Время, потраченное на выполнение программы: {minutes} минут и {seconds} секунд")

if __name__ == '__main__':
    asyncio.run(main())
