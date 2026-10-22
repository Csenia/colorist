"""
Русские переводы названий оттенков.
Используется, чтобы в отчёте и PDF название шло в формате "English (русский)".
"""

COLOR_RU = {
    # ── Light Summer ──
    'Powder Pink':      'пудрово-розовый',
    'Icy Blue':         'ледяной голубой',
    'Sky Blue':         'небесно-голубой',
    'Soft Lilac':       'мягкая сирень',
    'Mint':             'мятный',
    'Rose':             'розовый',
    'Light Periwinkle': 'светло-сиреневый',
    'Cool Aqua':        'прохладный аква',
    'Pale Plum':        'бледная слива',
    'Soft Raspberry':   'мягкая малина',
    'Icy Lavender':     'ледяная лаванда',
    'Light Teal':       'светлая бирюза',

    # ── Cool Summer ──
    'Cool Rose':        'прохладный розовый',
    'Navy':             'тёмно-синий',
    'Plum':             'слива',
    'Cool Grey':        'прохладный серый',
    'Teal':             'бирюзовый',
    'Raspberry':        'малиновый',
    'Periwinkle':       'сиренево-голубой',
    'Cool Emerald':     'прохладный изумрудный',
    'Soft Fuchsia':     'мягкая фуксия',
    'Slate Blue':       'серо-синий',
    'Deep Rose':        'глубокий розовый',
    'Cool Burgundy':    'прохладный бордовый',

    # ── Soft Summer ──
    'Dusty Rose':       'пыльно-розовый',
    'Soft Mauve':       'мягкий лиловый',
    'Muted Berry':      'приглушённый ягодный',
    'Taupe':            'тауп',
    'Cool Navy':        'прохладный тёмно-синий',
    'Sage':             'шалфейный',
    'Muted Lavender':   'приглушённая лаванда',
    'Soft Teal':        'мягкая бирюза',
    'Muted Plum':       'приглушённая слива',
    'Dusty Pink':       'пыльно-розовый',
    'Muted Olive':      'приглушённый оливковый',

    # ── Deep Winter ──
    'Burgundy':         'бордовый',
    'Emerald':          'изумрудный',
    'Royal Blue':       'королевский синий',
    'True Red':         'чистый красный',
    'Purple':           'фиолетовый',
    'Black':            'чёрный',
    'Pine Green':       'сосново-зелёный',
    'Sapphire':         'сапфировый',
    'Deep Plum':        'глубокая слива',
    'Cool Berry':       'прохладный ягодный',
    'Dark Teal':        'тёмная бирюза',
    'Wine':             'винный',

    # ── Clear Winter ──
    'Fuchsia':          'фуксия',
    'Bright Purple':    'яркий фиолетовый',
    'Cobalt':           'кобальтовый',
    'Magenta':          'маджента',
    'Hot Pink':         'ярко-розовый',
    'Clear Green':      'чистый зелёный',
    'Snow White':       'снежно-белый',

    # ── Cool Winter ──
    'Cool Red':         'прохладный красный',
    'Pine':             'сосновый',
    'Cool Emerald':     'прохладный изумрудный',
    'Cool Berry':       'прохладный ягодный',
    'Deep Rose':        'глубокий розовый',
    'Cool Teal':        'прохладная бирюза',
    'Slate Blue':       'серо-синий',
    'Cool Purple':      'прохладный фиолетовый',

    # ── Deep Autumn ──
    'Rust':             'ржавый',
    'Olive':            'оливковый',
    'Forest':           'лесной зелёный',
    'Mustard':          'горчичный',
    'Terracotta':       'терракотовый',
    'Chocolate':        'шоколадный',
    'Warm Plum':        'тёплая слива',
    'Deep Gold':        'глубокое золото',
    'Warm Teal':        'тёплая бирюза',
    'Brick':            'кирпичный',
    'Deep Coral':       'глубокий коралловый',

    # ── Soft Autumn ──
    'Camel':            'верблюжий',
    'Sage':             'шалфейный',
    'Muted Gold':       'приглушённое золото',
    'Dusty Peach':      'пыльно-персиковый',
    'Warm Rose':        'тёплый розовый',
    'Muted Rust':       'приглушённый ржавый',
    'Soft Teal':        'мягкая бирюза',
    'Warm Taupe':       'тёплый тауп',
    'Muted Coral':      'приглушённый коралловый',

    # ── Warm Autumn ──
    'Pumpkin':          'тыквенный',
    'Teal':             'бирюзовый',
    'Rust':             'ржавый',
    'Deep Gold':        'глубокое золото',
    'Warm Olive':       'тёплая олива',
    'Cinnamon':         'коричный',
    'Copper':           'медный',
    'Warm Red':         'тёплый красный',
    'Deep Coral':       'глубокий коралловый',

    # ── Light Spring ──
    'Peach':            'персиковый',
    'Coral':            'коралловый',
    'Light Gold':       'светлое золото',
    'Mint':             'мятный',
    'Sky':              'небесный',
    'Warm Pink':        'тёплый розовый',
    'Apricot':          'абрикосовый',
    'Light Turquoise':  'светлая бирюза',
    'Soft Yellow':      'мягкий жёлтый',
    'Warm Lilac':       'тёплая сирень',
    'Light Salmon':     'светло-лососевый',
    'Pale Coral':       'бледно-коралловый',

    # ── Warm Spring ──
    'Turquoise':        'бирюзовый',
    'Golden':           'золотой',
    'Warm Green':       'тёплый зелёный',
    'Sunny Yellow':     'солнечно-жёлтый',
    'Bright Teal':      'яркая бирюза',
    'Salmon':           'лососевый',
    'Golden Orange':    'золотисто-оранжевый',
    'Spring Green':     'весенний зелёный',

    # ── Clear Spring ──
    'Coral Red':        'кораллово-красный',
    'Apple Green':      'яблочно-зелёный',
    'Bright Coral':     'яркий коралловый',
    'Aqua':             'аква',
    'Golden Yellow':    'золотисто-жёлтый',
    'Coral Pink':       'кораллово-розовый',
    'Light Green':      'светло-зелёный',

    # ── Нейтрали (на случай, если где-то остались английские) ──
    'Light Grey':       'светло-серый',
    'Pearl':            'жемчужный',
    'Cold Beige':       'холодный беж',
    'Silver Grey':      'серебристо-серый',
    'White':            'белый',
    'Grey':             'серый',
    'Graphite':         'графит',
    'Mocha':            'мокко',
    'Pearl White':      'жемчужно-белый',
    'Soft Grey':        'мягкий серый',
    'Cold Beige-Grey':  'холодный бежево-серый',
    'Soft Graphite':    'мягкий графит',
    'Muted Navy':       'приглушённый тёмно-синий',
    'Cream':            'кремовый',
    'Charcoal':         'угольный',
    'Cool White':       'холодный белый',
    'Dark Grey':        'тёмно-серый',
    'Ice Grey':         'ледяной серый',
    'Warm Grey':        'тёплый серый',
    'Khaki':            'хаки',
    'Coffee':           'кофейный',
    'Dark Brown':       'тёмно-коричневый',
    'Sand':             'песочный',
    'Light Beige':      'светлый беж',
    'Ivory':            'слоновая кость',
    'Golden Beige':     'золотистый беж',
    'Light Brown':      'светло-коричневый',
    'Warm Beige':       'тёплый беж',
    'Chocolate':        'шоколадный',
    'Pine':             'сосновый',
}


def ru(name):
    """
    Возвращает 'English (русский)', если перевод есть.
    Иначе — исходное название.
    """
    if not name:
        return name
    # Если в названии уже есть скобка — значит, перевод уже подставлен
    if '(' in name and ')' in name:
        return name
    translation = COLOR_RU.get(name)
    if translation:
        return f'{name} ({translation})'
    return name


def ru_reason(reason):
    """Перевод причины для avoid, если понадобится."""
    return reason