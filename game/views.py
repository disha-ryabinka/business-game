from django.shortcuts import render
from django.http import JsonResponse
import json
import random
from django.views.decorators.csrf import csrf_exempt

def clear_game_session(request):
    """Полностью очищает сессию для новой игры"""
    # Удаляем всё
    if 'game_state' in request.session:
        del request.session['game_state']
    if 'tech' in request.session:
        del request.session['tech']
    if 'idea' in request.session:
        del request.session['idea']
    request.session.modified = True

def clear_game_session_view(request):
    """Очищает игровую сессию через API"""
    clear_game_session(request)
    return JsonResponse({'success': True})

@csrf_exempt
def reset_game(request):
    """Полный сброс игры - удаляет всё состояние"""
    if request.method == 'POST':
        print("="*50)
        print("=== СБРОС ИГРЫ ===")
        print(f"Сессия ДО сброса: {dict(request.session)}")
        
        # Полностью очищаем игровые данные из сессии
        keys_to_delete = ['game_state', 'tech', 'idea', 'idea_score']
        for key in keys_to_delete:
            if key in request.session:
                del request.session[key]
        
        request.session.modified = True
        print(f"Сессия ПОСЛЕ сброса: {dict(request.session)}")
        print("="*50)
        
        return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Метод не поддерживается'}, status=405)

def index(request):
    return render(request, 'game/index.html')

def module1(request):
    return render(request, 'game/module1.html')

def module2(request):
    return render(request, 'game/module2.html')

def module3(request):
    # При заходе на модуль 3 принудительно сбрасываем состояние игры
    if 'game_state' in request.session:
        del request.session['game_state']
    request.session.modified = True
    return render(request, 'game/module3.html')

@csrf_exempt
def save_idea(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            idea = data.get('idea')
            
            scores = {
                'game': 50,
                'education': 40,
                'shop': 30
            }
            
            request.session['idea'] = idea
            request.session['idea_score'] = scores.get(idea, 0)
            
            return JsonResponse({
                'success': True,
                'score': scores.get(idea, 0),
                'idea': idea
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'error': 'Метод не поддерживается'}, status=405)

@csrf_exempt
def save_tech(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            lang = data.get('lang')
            db = data.get('db')
            design = data.get('design')
            
            print(f"Сохранение технологий: lang={lang}, db={db}, design={design}")
            
            speed = 2
            reliability = 2
            bonus = 0
            
            if lang == 'python' and db == 'mongodb':
                speed = 3
                bonus += 10
            
            if lang == 'java' and db == 'mysql':
                reliability = 3
                bonus += 10
            
            if lang == 'javascript' and db == 'mongodb':
                speed = 3
                reliability = 2
            
            if design == 'fancy':
                bonus += 15
            
            total_score = 30 + bonus
            
            request.session['tech'] = {
                'lang': lang,
                'db': db,
                'design': design,
                'speed': speed,
                'reliability': reliability,
                'score': total_score
            }
            
            return JsonResponse({
                'success': True,
                'speed': speed,
                'reliability': reliability,
                'score': total_score
            })
        except Exception as e:
            print("Ошибка в save_tech:", str(e))
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'error': 'Метод не поддерживается'}, status=405)

@csrf_exempt
def get_initial_state(request):
    """Возвращает начальное состояние игры на основе выбранных технологий"""
    if request.method == 'GET':
        try:
            tech = request.session.get('tech', {})
            idea = request.session.get('idea', 'game')
            
            # Базовые значения зависят от выбора в модулях 1 и 2
            base_users = 100
            base_money = 0
            base_happiness = 3
            
            # Бонусы от технологий
            if tech:
                if tech.get('speed') == 3:
                    base_users = 150
                if tech.get('reliability') == 3:
                    base_happiness = 4
                if tech.get('design') == 'fancy':
                    base_users = int(base_users * 1.2)
            
            # Бонусы от идеи
            if idea == 'game':
                base_users = int(base_users * 1.3)
            elif idea == 'shop':
                base_money = 50
            
            return JsonResponse({
                'success': True,
                'users': base_users,
                'money': base_money,
                'happiness': base_happiness
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'error': 'Метод не поддерживается'}, status=405)

@csrf_exempt
def run_business(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            action = data.get('action')
            
            print("="*50)
            print(f"=== ЗАПРОС В run_business ===")
            print(f"Действие: {action}")
            
            # Получаем технологии из сессии
            tech = request.session.get('tech', {})
            idea = request.session.get('idea', 'game')
            
            # ПОЛУЧАЕМ состояние из сессии
            state = request.session.get('game_state', None)
            print(f"Состояние из сессии: {state}")
            
            # Если нет состояния - создаем новое на основе выбранных технологий
            if not state:
                print(f"Технологии: {tech}")
                print(f"Идея: {idea}")
                
                # Базовые значения
                base_users = 100
                base_money = 0
                base_happiness = 3
                
                # Бонусы от технологий
                if tech:
                    if tech.get('speed') == 3:
                        base_users = 150
                    if tech.get('reliability') == 3:
                        base_happiness = 4
                    if tech.get('design') == 'fancy':
                        base_users = int(base_users * 1.2)
                
                # Бонусы от идеи
                if idea == 'game':
                    base_users = int(base_users * 1.3)
                elif idea == 'shop':
                    base_money = 50
                
                state = {
                    'users': base_users,
                    'money': base_money,
                    'happiness': base_happiness,
                    'actions_left': 3,
                    'actions_done': 0
                }
                print(f"Создано НОВОЕ состояние: {state}")
            else:
                print(f"Используем СУЩЕСТВУЮЩЕЕ состояние: {state}")
            
            # ПРОВЕРЯЕМ, не закончилась ли уже игра
            if state['actions_done'] >= 3:
                print("⚠️ Игра уже закончена, новое действие не разрешено")
                return JsonResponse({
                    'success': True,
                    'users': state['users'],
                    'money': state['money'],
                    'happiness': state['happiness'],
                    'actions_left': 0,
                    'game_over': True,
                    'message': 'Игра уже закончена! Начни новую игру.'
                })
            
            message = ''
            action_performed = False
            
            # Выполняем действие с учётом технологий
            if action == 'ads':
                cost = 30
                # Если скорость 3 - реклама эффективнее
                users_gain = 50
                if tech and tech.get('speed') == 3:
                    users_gain = 70  # +20 пользователей за счёт скорости
                
                if state['money'] >= cost:
                    state['money'] -= cost
                    state['users'] += users_gain
                    state['happiness'] = max(1, state['happiness'] - 1)
                    message = f'📢 Реклама сработала! +{users_gain} пользователей (стоимость: ${cost})'
                    if users_gain > 50:
                        message += ' 🚀 Благодаря высокой скорости!'
                    action_performed = True
                else:
                    message = '❌ Недостаточно денег для рекламы!'
                    return JsonResponse({
                        'success': True,
                        'users': state['users'],
                        'money': state['money'],
                        'happiness': state['happiness'],
                        'actions_left': state['actions_left'],
                        'game_over': False,
                        'message': message
                    })
            
            elif action == 'fix':
                cost = 50
                # Если надёжность 3 - дешевле чинить баги
                if tech and tech.get('reliability') == 3:
                    cost = 30  # Скидка на починку
                
                if state['money'] >= cost:
                    state['money'] -= cost
                    state['happiness'] = min(5, state['happiness'] + 1)
                    message = f'🔧 Баги исправлены! (стоимость: ${cost})'
                    if cost < 50:
                        message += ' 💪 Спасибо надёжной архитектуре!'
                    action_performed = True
                else:
                    message = '❌ Недостаточно денег для исправления багов!'
                    return JsonResponse({
                        'success': True,
                        'users': state['users'],
                        'money': state['money'],
                        'happiness': state['happiness'],
                        'actions_left': state['actions_left'],
                        'game_over': False,
                        'message': message
                    })
            
            elif action == 'profit':
                # Базовая прибыль
                base_profit = state['users'] * state['happiness']
                
                # Модификаторы от технологий
                profit_multiplier = 1.0
                bonus_text = ''
                
                if tech:
                    if tech.get('speed') == 3:
                        profit_multiplier += 0.2  # +20% от скорости
                        bonus_text += ' 🚀'
                    if tech.get('reliability') == 3:
                        profit_multiplier += 0.15  # +15% от надёжности
                        bonus_text += ' 💪'
                    if tech.get('design') == 'fancy':
                        profit_multiplier += 0.1   # +10% от дизайна
                        bonus_text += ' ✨'
                
                # Модификаторы от идеи
                if idea == 'shop':
                    profit_multiplier += 0.3  # +30% для магазинов
                    bonus_text += ' 🛍️'
                elif idea == 'game':
                    profit_multiplier += 0.1  # +10% для игр
                    bonus_text += ' 🎮'
                
                profit = int(base_profit * profit_multiplier)
                state['money'] += profit
                
                message = f'💰 Собрано ${profit} прибыли!'
                if bonus_text:
                    message += f' Бонусы:{bonus_text}'
                
                action_performed = True
            
            # Если действие выполнено успешно - увеличиваем счетчики
            if action_performed:
                state['actions_done'] += 1
                state['actions_left'] = 3 - state['actions_done']
                print(f"✅ Действие выполнено. Теперь actions_done = {state['actions_done']}")
            
            # Проверяем, закончилась ли игра
            game_over = state['actions_done'] >= 3
            
            print(f"После действия {action}:")
            print(f"  actions_done: {state['actions_done']}")
            print(f"  actions_left: {state['actions_left']}")
            print(f"  money: {state['money']}")
            print(f"  game_over: {game_over}")
            
            # СОХРАНЯЕМ состояние в сессию
            request.session['game_state'] = state
            request.session.modified = True
            print(f"✅ Состояние сохранено в сессию")
            
            return JsonResponse({
                'success': True,
                'users': state['users'],
                'money': state['money'],
                'happiness': state['happiness'],
                'actions_left': state['actions_left'],
                'game_over': game_over,
                'message': message
            })
            
        except Exception as e:
            print("❌ Ошибка в run_business:", str(e))
            import traceback
            traceback.print_exc()
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'error': 'Метод не поддерживается'}, status=405)

@csrf_exempt
def final_result(request):
    if request.method == 'POST':
        try:
            state = request.session.get('game_state', {})
            money = state.get('money', 0) if state else 0
            
            # Определяем результат на основе денег
            if money >= 1000:
                result = 'win'
                message = '🏆 ТЫ СУПЕР-ПРОГРАММИСТ! Берём в команду!'
            elif money >= 500:
                result = 'good'
                message = '👍 Неплохо! Ещё немного практики — и ты профи'
            else:
                result = 'bad'
                message = '😅 Бывает! Попробуй ещё раз, выбери другие технологии'
            
            # Мемы для разных результатов
            memes = {
                'win': [
                    'https://i.imgflip.com/1ng63c.jpg',
                    'https://i.imgflip.com/79f2yz.jpg',
                ],
                'good': [
                    'https://i.imgflip.com/w1fbn.jpg',
                    'https://i.imgflip.com/18ys00.jpg',
                ],
                'bad': [
                    'https://i.imgflip.com/82sfnx.png',
                    'https://i.imgflip.com/6uh18b.png',
                ]
            }
            
            # Выбираем мем из соответствующей категории или общий список
            category_memes = memes.get(result, [])
            if category_memes:
                meme = random.choice(category_memes)
            else:
                # Запасные мемы
                fallback_memes = [
                    'https://i.imgflip.com/10tepp.jpg',
                    'https://i.imgflip.com/zxrfs.jpg',
                    'https://i.imgflip.com/ro9ck.jpg'
                ]
                meme = random.choice(fallback_memes)
            
            return JsonResponse({
                'success': True,
                'result': result,
                'message': message,
                'meme': meme,
                'money': money
            })
        except Exception as e:
            print("Ошибка в final_result:", str(e))
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'error': 'Метод не поддерживается'}, status=405)