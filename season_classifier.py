"""
Логика основана на трёх осях:
  - Тон (undertone): тёплый / холодный / нейтральный → по b* канала LAB
  - Светлота (lightness): светлый / средний / глубокий → по L*
  - Насыщенность (chroma/contrast): яркий / мягкий → по разнице L* кожи и волос
12 сезонов = 4 базовых × 3 подтипа.
"""


def _classify_undertone(skin_lab):
    """b* > 6 — тёплый, b* < -1 — холодный, иначе нейтральный."""
    b = skin_lab['b']
    a = skin_lab['a']
    score = b + 0.5 * a
    if score > 14:
        return 'warm'
    if score < -6:
        return 'cool'
    return 'neutral'


def _classify_lightness(skin_lab):
    L = skin_lab['L']
    if L > 72:
        return 'light'
    if L < 55:
        return 'deep'
    return 'medium'


def _classify_contrast(skin_lab, hair_lab):
    """
    Контраст между кожей и волосами по L*.
    Большая разница → яркий тип, малая → мягкий.
    """
    if hair_lab is None:
        return 'medium'
    import math
    dL = abs(skin_lab['L'] - hair_lab['L'])
    da = abs(skin_lab['a'] - hair_lab['a'])
    db = abs(skin_lab['b'] - hair_lab['b'])
    chroma = math.sqrt(da * da + db * db)
    score = dL + 0.5 * chroma
    if score > 45:
        return 'bright'
    if score < 25:
        return 'muted'
    return 'medium'


def classify_12_season(skin_lab, hair_lab, eye_lab):
    undertone = _classify_undertone(skin_lab)
    lightness = _classify_lightness(skin_lab)
    contrast  = _classify_contrast(skin_lab, hair_lab)

    # Нейтральный тон по умолчанию трактуем как прохладный,
    # т.к. большинство "нейтралов" в колористике тяготеют к Summer.
    if undertone == 'neutral':
        score = skin_lab['b'] + 0.5 * skin_lab['a']
        effective_undertone = 'warm' if score > 6 else 'cool'
    else:
        effective_undertone = undertone

    season_map = {
        # —— ЛЕТО (холодное) ——
        ('cool', 'light',  'medium'): 'Light Summer',
        ('cool', 'light',  'muted'):  'Light Summer',
        ('cool', 'medium', 'muted'):  'Soft Summer',
        ('cool', 'medium', 'medium'): 'Cool Summer',
        ('cool', 'deep',   'medium'): 'Cool Summer',

        # —— ЗИМА (холодное + яркое/тёмное) ——
        ('cool', 'deep',   'bright'): 'Deep Winter',
        ('cool', 'medium', 'bright'): 'Clear Winter',
        ('cool', 'deep',   'medium'): 'Cool Winter',

        # —— ОСЕНЬ (тёплое + глубокое/мягкое) ——
        ('warm', 'deep',   'medium'): 'Deep Autumn',
        ('warm', 'medium', 'muted'):  'Soft Autumn',
        ('warm', 'deep',   'bright'): 'Warm Autumn',

        # —— ВЕСНА (тёплое + светлое/яркое) ——
        ('warm', 'light',  'medium'): 'Light Spring',
        ('warm', 'medium', 'bright'): 'Warm Spring',
        ('warm', 'light',  'bright'): 'Clear Spring',
    }

    key = (effective_undertone, lightness, contrast)
    season = season_map.get(key, 'Soft Summer')

    # Пояснение для пользователя
    explanation = {
        'undertone': {'warm': 'тёплый', 'cool': 'прохладный',
                      'neutral': 'прохладно-нейтральный'}[undertone],
        'lightness': {'light': 'светлый', 'medium': 'средний',
                      'deep': 'глубокий'}[lightness],
        'contrast':  {'bright': 'высококонтрастный', 'medium': 'умеренно контрастный',
                      'muted': 'мягкий, приглушённый'}[contrast],
    }

    return {
        'season': season,
        'undertone': undertone,
        'lightness': lightness,
        'contrast':  contrast,
        'explanation': explanation,
        'raw': {
            'skin': skin_lab,
            'hair': hair_lab,
            'eye':  eye_lab,
        }
    }