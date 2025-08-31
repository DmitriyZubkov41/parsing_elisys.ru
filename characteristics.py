#Извлекаем из страницы характеристики и запишем в столбец B
#div itemprop="description">
def read_characteristics(soup):
    description_bloc = soup.find('div', itemprop="description") # div[itemprop="description"]
    if description_bloc:
        #print("Блок description_bloc не пустой")
        description_str = ''
        start = 0
        # 1 div class="table-row
        if description_bloc.find_all('div', class_="table-row"): #div[class="table-row"]
            print("1")
            rows = description_bloc.find_all('div', class_="table-row")
            for row in rows:
                # div class="table-head
                left_part = row.find('div', class_="table-head").text.strip()
                #print("left_part=", left_part)
                # div class="table-cell"
                right_part = row.find('div', class_="table-cell").text.strip()
                #print("right_part=", right_part)
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 2 div[class="technical-box"]
        elif description_bloc.find_all('div', class_="technical-box"):
            print("2")
            rows = description_bloc.find_all('div', class_="technical-box")
            for row in rows:
                # div class="technical-left"
                left_part = row.find('div', class_="technical-left").text.strip()
                #print("left_part=", left_part)
                # div class="technical-right"
                right_part = row.find('div', class_="technical-right").text.strip()
                #print("right_part=", right_part)
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 3. dl dt dd
        elif description_bloc.find_all('dl'):
            print("3")
            if len(description_bloc.select('dl span')) == 1:
                description_str = description_bloc.select('dl span')[0].text
            elif description_bloc.select('dl dt') and description_bloc.select('dl dd'):
                #print("3.2")
                for row in zip(description_bloc.select('dl dt'), description_bloc.select('dl dd')):
                    left_part = row[0].text.strip()
                    right_part = row[1].text.strip().replace("\n", " ").strip()
                    if start == 0:
                        description_str = f'{left_part} - {right_part}'
                        start = 1
                    else:
                        description_str += f'\n{left_part} - {right_part}'
            elif description_bloc.select('dl tr'):
                #print("3.3")
                rows = description_bloc.select('dl tr')
                for row in rows:
                    if len(row.find_all('td')) == 2:
                        left_part = row.find('td').text.strip()
                        right_part = row.find_all('td')[1].text.strip()
                        if left_part == '' or right_part == '':
                            continue
                        if start == 0:
                            description_str = f'{left_part} - {right_part}'
                            start = 1
                        else:
                            description_str += f'\n{left_part} - {right_part}' 
        # 4. tr
        elif description_bloc.find_all('tr'):
            print("4_TABLE")
            #print('div[itemprop="description"]=', description_bloc.text.strip())
            for tr_row in description_bloc.find_all("tr"):
                # 1.1 td td
                if len(tr_row.select("td")) == 2:
                    #print("tr_row=", tr_row)
                    left_str = tr_row.find_all('td')[0].text.strip()
                    #print("left_str=", left_str)
                    if tr_row.find_all('td')[1].find('button'):
                        right_str = ''
                    else:
                        right_str = tr_row.find_all('td')[1].text.strip()
                    #print("right_str=", right_str)
                    if left_str == '' and right_str == '':
                        continue
                    if start == 0:
                        description_str = f'{left_str} - {right_str}'
                        start = 1
                    else:
                        description_str += f'\n{left_str} - {right_str}'
                # 1.2 th td
                elif len(tr_row.select("th")) == 1 and len(tr_row.select("td")) == 1:
                    #print("1.2")
                    #left_part = ''
                    #right_part = ''
                    # Считываем строку one_str или левую и правую части
                    #print("tr_row.select('th')=", tr_row.select('th'))
                    left_part = tr_row.find('th').text.strip()
                    #print("left_part=", left_part)
                    right_part = tr_row.find('td').text.strip()
                    if start == 0:
                        description_str = f'{left_part} - {right_part}'
                        start = 1
                    else:
                        description_str += f'\n{left_part} - {right_part}'
                # 1.3 th th
                elif len(tr_row.select("th")) == 2:
                    #print("1.3")
                    # Считываем строку one_str или левую и правую части
                    #print("tr_row.select('th')=", tr_row.select('th'))
                    left_part = tr_row.find('th').text.strip()
                    #print("left_part=", left_part)
                    right_part = tr_row.find_all('th')[1].text.strip()
                    if start == 0:
                        description_str = f'{left_part} - {right_part}'
                        start = 1
                    else:
                        description_str += f'\n{left_part} - {right_part}'
                #1.4
                if len(tr_row.select("td")) == 3:
                    #print("1.4")
                    left_str = tr_row.find_all('td')[0].text.strip()
                    #print("left_str=", left_str)
                    if tr_row.find_all('td')[2].text != '':
                        right_str = tr_row.find_all('td')[2].text.strip()
                    else:
                        #print("perenos")
                        continue
                    #print("right_str=", right_str)
                    if left_str == '' and right_str == '':
                        continue
                    if start == 0:
                        description_str = f'{left_str} - {right_str}'
                        start = 1
                    else:
                        description_str += f'\n{left_str} - {right_str}'
                #1.5
                if len(tr_row.select("td")) == 1:
                    #print("1.5")
                    if start == 0:
                        description_str = tr_row.text.strip()
                        start = 1
                    else:
                        description_str += f'\n{tr_row.text.strip()}'
        # 5. div class="one_ets tr
        elif len(description_bloc.find_all('div', class_="one_ets tr")) > 1:
            print("5")
            # div class="one_ets tr"
            descriptions_div = description_bloc.find_all('div', class_="one_ets tr")
            for description_div in descriptions_div:
                # div class="ets_left td top"
                if description_div.find('div', class_="ets_left td top"):
                    left_str = description_div.find('div', class_="ets_left td top").text
                    if len(left_str) > 50 or len(left_str) == 0:
                        continue
                else:
                    left_str = ''
                #print("left_str=", left_str)
                if description_div.find('div', class_="ets_right td top"):
                    right_str = description_div.find('div', class_="ets_right td top").text
                else:
                    right_str = "Нет"
                #print("right_str=", right_str)
                if start == 0:
                    description_str = f'{left_str} - {right_str}'
                    start = 1
                else:
                    description_str += f'\n{left_str} - {right_str}'
        # 6. div class="spec-table__body"
        elif description_bloc.find_all('div', class_="spec-table__body"):
            print("6")
            rows = description_bloc.find_all('div', class_="spec-table__body")
            for row in rows:
                # 4.1 Текст находится внутри тегов FONT
                if row.find_all('font'):
                    font_lst = row.find_all('font')
                    # Читаем строку one_str
                    for i in range(len(font_lst)):
                        if i == 0:
                            one_str = f'{font_lst[0].text} - '
                        elif i > 0:
                            one_str += font_lst[i].text
                    # print("one_str=", one_str)
                    if start == 0:
                        description_str = one_str
                        start = 1
                    else:
                        description_str += f'\n{one_str}'
                #4.2 Текст находится внутри двух тегов P
                elif len(row.find_all('p')) == 2:
                    p_lst = row.find_all('p')
                    for i in range(len(p_lst)):
                        if i == 0:
                            one_str = f'{p_lst[0].text} - '
                        elif i > 0:
                            one_str += p_lst[i].text
                    #print("one_str=", one_str)
                    if start == 0:
                        description_str = one_str
                        start = 1
                    else:
                        description_str += f'\n{one_str}'
                #4.3 p ul
                elif len(row.find_all('p')) == 1 and len(row.find_all('ul')) == 1:
                    left_part = row.find('p').text.strip()
                    #print("left_part=", left_part)
                    right_part = row.find('ul').text.strip()
                    #print("right_part=", right_part)
                    if start == 0:
                        description_str = f'{left_part} - {right_part}'
                        start = 1
                    else:
                        description_str += f'\n{left_part} - {right_part}'
        # 7 div class="div class="table__row"
        elif description_bloc.find_all('div', class_="table__row"):
            print("7")
            rows = description_bloc.find_all('div', class_="table__row")
            for row in rows:
                left_part = right_part = ''
                if len(row.find_all('div', class_="table__cell")) == 2:
                    left_part = row.find_all('div', class_="table__cell")[0].text.strip()
                    #print("left_part=", left_part)
                    right_part = row.find_all('div', class_="table__cell")[1].text.strip()
                    #print("right_part=", right_part)
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        #  8 div class="col-md-12 panel-content"
        elif description_bloc.select('div[class="col-md-12 panel-content"]'):
            print("8")
            rows = description_bloc.select('div[class="col-md-12 panel-content"]')
            for row in rows:
                try:
                    left_part = row.find('div', class_="col-md-4 panel-content-left").text.strip()
                    right_part = row.find('div', class_="col-md-8 panel-content-right").text.strip()
                    #print("left_part=", left_part)
                    #print("right_part=", right_part)
                except:
                    continue
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 9 div class="row"
        #elif description_bloc.find_all('div', class="row"): # div[class="row"]
        elif description_bloc.select('div[class="row"]'): # div[class="row"]
            print('9')
            #print('div[itemprop="description"]=', description_bloc.text.strip())
            for div_row in description_bloc.find_all('div', class_="row"): 
                #print("div_row=", div_row.text)
                #left_part = right_part = ''
                # 5.1 два тега font
                if len(div_row.find_all('font')) == 2:
                    left_part = div_row.find('font').text.strip()
                    right_part = div_row.find_all('font')[1].text.strip()
                # 5.2
                elif len(div_row.select('p')) == 2:
                    left_part = div_row.find('p').text.strip()
                    right_part = div_row.find_all('p')[1].text.strip()
                # 5.3 div class="col-md-4 и div class="col-md-8
                elif div_row.select('div[class^="col-md-4"]') and div_row.select('div[class^="col-md-8"]'):
                    left_part = div_row.find('div', class_="col-md-4").text.strip()
                    #print("left_part=", left_part)
                    right_part = div_row.find('div', class_="col-md-8").text.strip()
                elif div_row.select('div[class^="col-sm-5"]') and div_row.select('div[class^="col-sm-7"]'):
                    left_part = div_row.find('div', class_="col-sm-5").text.strip()
                    #print("left_part=", left_part)
                    right_part = div_row.find('div', class_="col-sm-7").text.strip()
                else:
                    continue
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 10 p class="MsoNormal"
        elif description_bloc.find_all('p', class_="MsoNormal"): # p[class="MsoNormal"]
            print("10")
            p_lst = description_bloc.find_all('p', class_="MsoNormal")
            for row in p_lst:
                if start == 0:
                    description_str = row.text
                    start = 1
                else:
                    if row != '':
                        description_str += f'\n{row.text}'
            # p class="MsoListParagraphCxSpFirst"
            if description_bloc.find('p', class_="MsoListParagraphCxSpFirst"):
                #print("6_1")
                if len(description_bloc.find('p', class_="MsoListParagraphCxSpFirst").find_all('span')) == 5:
                    left_part = description_bloc.select('p[class="MsoListParagraphCxSpFirst"] span')[2].text.strip()
                    right_part = description_bloc.select('p[class="MsoListParagraphCxSpFirst"] span')[4].text.strip()
                    description_str += f'\n{left_part} - {right_part}'
                elif len(description_bloc.find('p', class_="MsoListParagraphCxSpFirst").find_all('span')) == 3:
                    first_str = description_bloc.select('p[class="MsoListParagraphCxSpFirst"] span')[2].text.strip()
                    description_str += f'\n{first_str}'
            if description_bloc.find_all('p', class_="MsoListParagraphCxSpMiddle"):
                #print("6_2")
                p_rows = description_bloc.find_all('p', class_="MsoListParagraphCxSpMiddle")
                #print("len=", len(p_rows))
                for row in p_rows:
                    if len(row.find_all('span')) == 4:
                        left_part = row.find_all('span')[1].text.strip()
                        right_part = row.find_all('span')[3].text.strip()
                        description_str += f'\n{left_part} - {right_part}'
                    elif len(row.find_all('span')) == 5:
                        left_part = row.find_all('span')[2].text.strip()
                        right_part = row.find_all('span')[4].text.strip()
                        description_str += f'\n{left_part} - {right_part}'
                    else:
                        #print("span=2", row.find_all('span')[2].text.strip())
                        description_str += f"\n{row.find_all('span')[2].text.strip()}"
            if description_bloc.find('p', class_="MsoListParagraphCxSpLast"):
                if len(description_bloc.find('p', class_="MsoListParagraphCxSpLast").find_all('span')) == 5:
                    #print("6_3")
                    left_part = description_bloc.select('p[class="MsoListParagraphCxSpLast"] span')[2].text.strip()
                    right_part = description_bloc.select('p[class="MsoListParagraphCxSpLast"] span')[4].text.strip()
                    description_str += f'\n{left_part} - {right_part}'
                elif len(description_bloc.find('p', class_="MsoListParagraphCxSpLast").find_all('span')) == 3:
                    #print("6_4")
                    last_str = description_bloc.select('p[class="MsoListParagraphCxSpLast"] span')[2].text.strip()
                    #print("last_str=", last_str)
                    description_str += f'\n{last_str}'
        # 11 div class="TechSpec__content__2E2e_"
        elif description_bloc.find_all('div', class_="TechSpec__content__2E2e_"):
            print("11")
            font_rows = description_bloc.select('div[class="TechSpec__content__2E2e_"] font')
            for font_row in font_rows:
                #print("font_row=", font_row.text)
                if start == 0:
                    description_str = font_row.text
                    start = 1
                else:
                    description_str += f'\n{font_row.text}'
        # 12 div class="b2b-product-spec-col"
        elif description_bloc.find_all('div', class_="b2b-product-spec-col"):
            print("12")
            rows = description_bloc.find_all('div', class_="b2b-product-spec-col") # div[class="b2b-product-spec-col"]
            for row in rows:
                span_lst = row.find_all('span')
                if len(span_lst) > 1:
                    if start == 0:
                        description_str = f'{span_lst[0].text.strip()} - {span_lst[1].text.strip()}'
                        start = 1
                    else:
                        description_str += f'\n{span_lst[0].text.strip()} - {span_lst[1].text.strip()}'
        # 13 div[class="spec-item]
        elif description_bloc.find_all('div', class_="spec-item"):
            print("13")
            rows = description_bloc.find_all('div', class_="spec-item")
            for row in rows:
                if row.find('font'):
                    left_part = row.find('font').text.strip()
                    #print("left_part=", left_part)
                    right_part = ''
                    for font in row.find_all('font')[1:]:
                        #print("font=", font.text)
                        right_part += f' {font.text}'
                    #print("right_part=", right_part)
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 13 div class="property__block--2ADl2"
        elif description_bloc.find_all('div', class_="property__block--2ADl2"):
            print("13")
            rows = description_bloc.find_all('div', class_="property__block--2ADl2")
            for row in rows:
                if len(row.find_all('span')) > 1:
                    left_part = row.find_all('span')[0].text.strip()
                    right_part = row.find_all('span')[1].text.strip()
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 15 нет div
        elif description_bloc.find('div') == None:
            print("15")
            description_str = description_bloc.text.strip()
        # 16
        elif description_bloc.find_all('div', class_="spec_item"):
            print("16")
            rows = description_bloc.find_all('div', class_="spec_item")
            for row in rows:
                left_part = row.find('div', class_="spec_item_name").text.strip()
                #print("left_part=", left_part)
                right_part = row.find('div', class_="spec_item_value").text.strip()
                #print("right_part=", right_part)
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 17 div class="c-bb-prod-specs__spec-row secondary-text"
        elif description_bloc.find_all('div', class_="c-bb-prod-specs__spec-row secondary-text"):
            print("17")
            rows = description_bloc.find_all('div', class_="c-bb-prod-specs__spec-row secondary-text")
            for row in rows:
                left_part = row.find_all('span')[0].text.strip()
                #print("left_part=", left_part)
                right_part = row.find_all('span')[1].text.strip()
                #print("right_part=", right_part)
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 18 div class="spec-data"
        elif description_bloc.find_all('div', class_="spec-data"):
            print("18")
            rows = description_bloc.find_all('div', class_="spec-data")
            for row in rows:
                if start == 0:
                    description_str = row.text.strip()
                    start = 1
                else:
                    description_str += f'\n{row.text.strip()}'
        # 19 li
        elif description_bloc.find_all('li'):
            print("19")
            rows = description_bloc.find_all('li')
            for row in rows:
                if row.text == '':
                    continue
                else:
                    if len(row.find_all('span')) == 2:
                        left_part = row.find_all('span')[0].text.strip()
                        #print("left_part=", left_part)
                        right_part = row.find_all('span')[1].text.strip()
                        #print("right_part=", right_part)
                    elif len(row.find_all('span')) == 3:
                        left_part = row.find_all('span')[1].text.strip()
                        #print("left_part=", left_part)
                        right_part = row.find_all('span')[2].text.strip()
                        #print("right_part=", right_part)
                if start == 0:
                    description_str = row.text.strip()
                    start = 1
                else:
                    description_str += f'\n{row.text.strip()}'
        #20 div class="col-md-12 panel-content"
        elif description_bloc.find_all('div', class_="col-md-12 panel-content"):
            print("20")
            rows = description_bloc.find_all('div', class_="col-md-12 panel-content")
            for row in rows:
                left_part = row.find('div', class_="col-md-4 panel-content-left").text.strip()
                #print("left_part=", left_part)
                right_part = row.find('div', class_="col-md-8 panel-content-right").text.strip()
                #print("right_part=", right_part)
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        #21 div class="specifications__details-item"
        elif description_bloc.find_all('div', class_="specifications__details-item"):
            print("21")
            rows = description_bloc.find_all('div', class_="specifications__details-item")
            for row in rows:
                left_part = row.find('div', class_="specifications__details-item-name").text.strip()
                right_part = row.find('div', class_="specifications__details-item-val").text.strip()
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        #22 div class="row no-gutters my-2 align-items-end"
        elif description_bloc.find_all('div', class_="row no-gutters my-2 align-items-end"):
            print("22")
            rows = description_bloc.find_all('div', class_="row no-gutters my-2 align-items-end")
            for row in rows:
                left_part = row.find('div', class_="col-6 col-md-8 field-ex-name").text.strip()
                right_part = row.find('div', class_="col-6 col-md-4").text.strip()
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        #23 div[class^="even"]
        elif description_bloc.select('div[class^="even"]'):
            print("23")
            rows = description_bloc.select('div[class^="even"]')
            for row in rows:
                if len(row.select('div[class^="px-4 py-2 text-typography"]')) == 2:
                    left_part = row.select('div[class^="px-4 py-2 text-typography"]')[0].text.strip()
                    right_part = row.select('div[class^="px-4 py-2 text-typography"]')[1].text.strip()
                    #print("left_part=", left_part)
                    if start == 0:
                        description_str = f'{left_part} - {right_part}'
                        start = 1
                    else:
                        description_str += f'\n{left_part} - {right_part}'
        #24 div[class^="list-row"]
        elif description_bloc.select('div[class^="list-row"]'):
            print("24")
            rows = description_bloc.select('div[class^="list-row"]')
            for row in rows:
                left_part = row.find('div', class_="title-grid").text.strip()
                right_part = row.find('div', class_="content-grid").text.strip()
                if left_part == '' or right_part == '': continue
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 25 div class="wd-datalist__group"
        elif description_bloc.select('div[class="wd-datalist__group"]'):
            print("25")
            rows = description_bloc.select('div[class="wd-datalist__group"]')
            for row in rows:
                left_part = row.find('div', class_="wd-datalist__term").text.strip()
                right_part = row.find('div', class_="wd-datalist__value").text.strip()
                if left_part == '' or right_part == '': continue
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 26 div class="row data_row f_gray"
        elif description_bloc.select('div[class="row data_row f_gray"]'):
            print("26")
            rows = description_bloc.select('div[class="row data_row f_gray"]')
            for row in rows:
                try:
                    left_part = row.find('div', class_="col-md-4 col-sm-6 col-xs-6").text.strip()
                    right_part = row.find('div', class_="col-md-8 col-sm-6 col-xs-6").text.strip()
                    #print("left_part=", left_part)
                    #print("right_part=", right_part)
                except:
                    continue
                if start == 0:
                    description_str = f'{left_part} - {right_part}'
                    start = 1
                else:
                    description_str += f'\n{left_part} - {right_part}'
        # 24 Не вошел
        else:
            description_str = "Не прочитал характеристики"
            print("Не прочитал характеристики")
        
    # если нет 'div', itemprop="description"
    else:
        print("Нет тега div [itemprop=description]")
        description_str = "Нет тега div [itemprop=description]"

    return description_str
