import random
from django.shortcuts import render, redirect
from .models import WinningNumber, LottoTicket
from django.contrib.admin.views.decorators import staff_member_required

def purchase(request):
    try:
        latest_draw = WinningNumber.objects.order_by('-draw_number').first()
        current_draw = latest_draw.draw_number
    except AttributeError:
        current_draw = 0 
    
    context = {'current_draw': current_draw}

    if request.method == 'POST':
        buyer_name = request.POST.get('buyer_name')
        pin = request.POST.get('pin')
        purchase_type = request.POST.get('purchase_type')
        
        numbers = [] 

        if purchase_type == 'auto':
            numbers = random.sample(range(1, 46), 6)
            numbers.sort()
        else:
            try:
                numbers = [
                    int(request.POST.get('n1')),
                    int(request.POST.get('n2')),
                    int(request.POST.get('n3')),
                    int(request.POST.get('n4')),
                    int(request.POST.get('n5')),
                    int(request.POST.get('n6')),
                ]
                if None in numbers: 
                    raise ValueError
            
            except (ValueError, TypeError):
                context['error_message'] = "수동 구매 시 6개 숫자를 모두 올바르게 입력해야 합니다."
                return render(request, 'lotto/purchase.html', context)

        new_ticket = LottoTicket.objects.create(
            buyer_name=buyer_name,
            pin=pin,
            draw=current_draw, 
            number1=numbers[0],
            number2=numbers[1],
            number3=numbers[2],
            number4=numbers[3],
            number5=numbers[4],
            number6=numbers[5],
        )
        
        return redirect('lotto:confirm', ticket_id=new_ticket.id) 

    else:
        return render(request, 'lotto/purchase.html', context)
    
def index(request):
    context = {} 
    return render(request, 'lotto/index.html', context)

def check(request):
    return render(request, 'lotto/check.html')

def results(request):
    if request.method == 'POST':
        buyer_name = request.POST.get('buyer_name')
        pin = request.POST.get('pin')

        try:
            latest_draw = WinningNumber.objects.order_by('-draw_number').first()
            draw_number = latest_draw.draw_number

            is_drawn = latest_draw.number1 is not None 

        except AttributeError: 
            return redirect('lotto:index') 

        my_tickets = LottoTicket.objects.filter(
            buyer_name=buyer_name, 
            pin=pin, 
            draw=draw_number
        )

        my_tickets_results = []

        if is_drawn:
            winning_numbers_set = {
                latest_draw.number1, latest_draw.number2, latest_draw.number3,
                latest_draw.number4, latest_draw.number5, latest_draw.number6
            }
            bonus_number = latest_draw.bonus_number

            for ticket in my_tickets:
                my_numbers_set = {
                    ticket.number1, ticket.number2, ticket.number3,
                    ticket.number4, ticket.number5, ticket.number6
                }

                match_count = len(my_numbers_set.intersection(winning_numbers_set))

                rank = "꽝"
                if match_count == 6:
                    rank = "1등"
                elif match_count == 5 and bonus_number in my_numbers_set:
                    rank = "2등"
                elif match_count == 5:
                    rank = "3등"
                elif match_count == 4:
                    rank = "4등"
                elif match_count == 3:
                    rank = "5등"

                my_tickets_results.append((ticket, match_count, rank))

        else: 
            for ticket in my_tickets:
                my_tickets_results.append((ticket, "추첨 전", "추첨 전"))

        context = {
            'buyer_name': buyer_name,
            'pin': pin,
            'draw_number': draw_number,
            'winning_numbers': latest_draw if is_drawn else None,
            'my_tickets_results': my_tickets_results,
        }
        return render(request, 'lotto/results.html', context)

    else: 
        return redirect('lotto:check')

def confirm(request, ticket_id):
        try:
            ticket = LottoTicket.objects.get(id=ticket_id)
        except LottoTicket.DoesNotExist:
            return redirect('lotto:index') 
        
        context = {'ticket': ticket}
        return render(request, 'lotto/confirm.html', context)

@staff_member_required(login_url='/admin/login/')
def draw(request):
    try:
        latest_draw = WinningNumber.objects.order_by('-draw_number').first()

        if latest_draw.number1 is not None:
            context = {
                'draw_number': latest_draw.draw_number,
                'error_message': f"{latest_draw.draw_number}회차는 이미 추첨이 완료되었습니다."
            }
            return render(request, 'lotto/draw.html', context)

    except AttributeError:
        context = {'draw_number': 'N/A', 'error_message': "추첨할 회차가 없습니다."}
        return render(request, 'lotto/draw.html', context)

    if request.method == 'POST':
        numbers = random.sample(range(1, 46), 7)
        bonus_num = numbers.pop(random.randint(0,6))
        numbers.sort() 

        latest_draw.number1 = numbers[0]
        latest_draw.number2 = numbers[1]
        latest_draw.number3 = numbers[2]
        latest_draw.number4 = numbers[3]
        latest_draw.number5 = numbers[4]
        latest_draw.number6 = numbers[5]
        latest_draw.bonus_number = bonus_num
        latest_draw.save()

        return redirect('lotto:index')

    else:
        context = {'draw_number': latest_draw.draw_number}
        return render(request, 'lotto/draw.html', context)
    
@staff_member_required(login_url='/admin/login/')
def sales_report(request):
    all_tickets = LottoTicket.objects.order_by('-created_at')
    context = {'all_tickets': all_tickets}

    return render(request, 'lotto/sales_report.html', context)

@staff_member_required(login_url='/admin/login/')
def winner_report(request):
    try:
        latest_draw = WinningNumber.objects.order_by('-draw_number').first()
        draw_number = latest_draw.draw_number
        is_drawn = latest_draw.number1 is not None 
    except AttributeError:
        context = {'error_message': "아직 회차 정보가 없습니다."}
        return render(request, 'lotto/winner_report.html', context)

    if not is_drawn:
        context = {'error_message': f"{draw_number}회차는 아직 추첨이 완료되지 않았습니다."}
        return render(request, 'lotto/winner_report.html', context)

    winning_numbers_set = {
        latest_draw.number1, latest_draw.number2, latest_draw.number3,
        latest_draw.number4, latest_draw.number5, latest_draw.number6
    }
    bonus_number = latest_draw.bonus_number

    all_tickets = LottoTicket.objects.filter(draw=draw_number)

    winners_list = []

    for ticket in all_tickets:
        my_numbers_set = {
            ticket.number1, ticket.number2, ticket.number3,
            ticket.number4, ticket.number5, ticket.number6
        }

        match_count = len(my_numbers_set.intersection(winning_numbers_set))

        rank = "꽝"
        if match_count == 6:
            rank = "1등"
        elif match_count == 5 and bonus_number in my_numbers_set:
            rank = "2등"
        elif match_count == 5:
            rank = "3등"
        elif match_count == 4:
            rank = "4등"
        elif match_count == 3:
            rank = "5등"

        if rank != "꽝":
            winners_list.append((ticket, rank))

    context = {
        'draw_number': draw_number,
        'winners_list': winners_list,
    }
    return render(request, 'lotto/winner_report.html', context)