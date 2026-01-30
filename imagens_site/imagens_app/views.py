import uuid

from django.shortcuts import render
from .models import Photo, Requirement, Evaluation, Timestamp
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.models import User

from django.shortcuts import redirect
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import logout

import os
import random
import json
import datetime
import shutil
import requests

from django.shortcuts import redirect
from .conf import Config

#python-decouple par instalar nas tools
from decouple import config

import logging

from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.messages.api import MessageFailure
from django.http import (
    HttpResponseBadRequest,
    HttpResponseRedirect,
    HttpResponseServerError,
    HttpRequest,
)
from django.shortcuts import redirect, render
from django.urls import reverse
from django.urls.exceptions import NoReverseMatch


logger = logging.getLogger(__name__)







def avaliacao(request):

    used_photos_ids = request.session.get('used_photos_ids', [])
    used_requirements_ids = request.session.get('used_requirements_ids', [])
    number_interactions = request.session.get('number_interactions', 0)
    random_requirement_id = request.session.get('random_requirement_id', 0)
    number_interactions_value = request.session.get('number_interactions_value', 300)
    verifier_first_time = request.session.get('verifier_first_time', 0)
    interaction_photo_length = request.session.get('interaction_photo_length', 0)
    start_time_variable = request.session.get('start_time_variable', 0)
    middle_time_variable = request.session.get('middle_time_variable', 0)
    end_time_variable = request.session.get('end_time_variable',0)

    if verifier_first_time == 0:
        start_time_variable = datetime.datetime.now()
        request.session['start_time_variable'] = start_time_variable.isoformat()

    try:
        if request.method == 'POST' and request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest':
            try:
                submit_evaluation(request)
                number_interactions += 1
                request.session['number_interactions'] = number_interactions

                data = json.loads(request.body)
                photo_id = data.get('photo_id')
                photo_id = int(photo_id)
                used_photos_ids.append(photo_id)
                request.session['used_photos_ids'] = used_photos_ids

                return JsonResponse({'message': 'Avaliação enviada com sucesso.'})
            except Exception as e:
                return JsonResponse({'error': str(e)}, status=400)
        else:

            something_to_evaluate = Evaluation.objects.filter(FinalEvaluation=-1)
            print("something_to_evaluate length: ", len(something_to_evaluate))

            if len(something_to_evaluate) != 0:

                if random_requirement_id == 0:
                    random_requirement = get_new_random_requirement(used_requirements_ids)
                    random_requirement_id = random_requirement.id_requirement

                question = Requirement.objects.get(id_requirement=random_requirement_id).requirement_question
                reverse_binary = Requirement.objects.get(id_requirement=random_requirement_id).reverse_binary
                right_way = Requirement.objects.get(id_requirement=random_requirement_id).right_way
                wrong_way = Requirement.objects.get(id_requirement=random_requirement_id).wrong_way
                requirement_def = Requirement.objects.get(id_requirement=random_requirement_id).requirement_def

                while len(used_requirements_ids) < 3:

                    new_requirement_id_helper = request.session.get('new_requirement_id_helper', 0)
                    verifier_second_time = request.session.get('verifier_second_time', 0)

                    if number_interactions < number_interactions_value:
                        print("ENTREI NO PRIMEIRO IF PRINCIPAL")


                        if new_requirement_id_helper == 1:
                            random_requirement_id = request.session.get('random_requirement_id', 0)

                            question = Requirement.objects.get(id_requirement=random_requirement_id).requirement_question
                            reverse_binary = Requirement.objects.get(id_requirement=random_requirement_id).reverse_binary
                            right_way = Requirement.objects.get(id_requirement=random_requirement_id).right_way
                            wrong_way = Requirement.objects.get(id_requirement=random_requirement_id).wrong_way
                            requirement_def = Requirement.objects.get(id_requirement=random_requirement_id).requirement_def

                            new_requirement_id_helper = 0
                            request.session['new_requirement_id_helper'] = new_requirement_id_helper

                        if random_requirement_id == 12:
                            photos_to_evaluate_from_TEN = Evaluation.objects.filter(requirement_id=10, FinalEvaluation=1)
                            photos_to_evaluate_from_TWELVE = Evaluation.objects.filter(requirement_id=random_requirement_id, FinalEvaluation=-1)

                            photos_to_evaluate = []

                            for photo_TEN in photos_to_evaluate_from_TEN:
                                for photo_TWELVE in photos_to_evaluate_from_TWELVE:
                                    if photo_TEN.photo == photo_TWELVE.photo:
                                        photos_to_evaluate.append(photo_TEN)

                            possible_photos_length = len(photos_to_evaluate)
                        else:
                            photos_to_evaluate = Evaluation.objects.filter(requirement_id=random_requirement_id, FinalEvaluation=-1)
                            possible_photos_length = len(photos_to_evaluate)

                        new_id_help = 0

                        while (possible_photos_length == 0 and (verifier_first_time == 0 or verifier_second_time == 2)) or (random_requirement_id == 12 and possible_photos_length < 500 and (verifier_first_time == 0 or verifier_second_time == 2)):
                            random_requirement = get_new_random_requirement(used_requirements_ids)
                            new_id_help = random_requirement.id_requirement
                            if new_id_help == 12:
                                photos_to_evaluate = Evaluation.objects.filter(requirement_id=10, FinalEvaluation=1)
                                possible_photos_length = len(photos_to_evaluate)

                            else:
                                photos_to_evaluate = Evaluation.objects.filter(requirement_id=random_requirement_id,FinalEvaluation=-1)
                                possible_photos_length = len(photos_to_evaluate)


                        if new_id_help != 0:
                            if verifier_second_time == 2:
                                used_requirements_ids = used_requirements_ids[:-1]

                            used_requirements_ids.append(new_id_help)
                            random_requirement_id = new_id_help
                            question = Requirement.objects.get(id_requirement=random_requirement_id).requirement_question
                            reverse_binary = Requirement.objects.get(id_requirement=random_requirement_id).reverse_binary
                            right_way = Requirement.objects.get(id_requirement=random_requirement_id).right_way
                            wrong_way = Requirement.objects.get(id_requirement=random_requirement_id).wrong_way
                            requirement_def = Requirement.objects.get(id_requirement=random_requirement_id).requirement_def

                            request.session['used_requirements_ids'] = used_requirements_ids
                            request.session['random_requirement_id'] = new_id_help
                        else:
                            if len(used_requirements_ids) == 0:
                                used_requirements_ids.append(random_requirement_id)
                                request.session['used_requirements_ids'] = used_requirements_ids
                                request.session['random_requirement_id'] = random_requirement_id
                            else:
                                check_esta_na_lista = 0
                                for ids_used in used_requirements_ids:
                                    if ids_used == random_requirement_id:
                                        request.session['random_requirement_id'] = random_requirement_id
                                        check_esta_na_lista = 1

                                if check_esta_na_lista == 0:
                                    used_requirements_ids.append(random_requirement_id)
                                    request.session['used_requirements_ids'] = used_requirements_ids
                                    request.session['random_requirement_id'] = random_requirement_id

                        # FAZER DESTA MANEIRA PODE FAZER COM QUE VÁ DEMORAR MUITO AO FIM, MAS PODE SER FEITO POR MIM AO FIM, VISTO SEREM CASOS DE POUCAS FOTOS JÁ
                        if verifier_first_time == 0 or verifier_second_time == 2:
                            interaction_photo_length = possible_photos_length
                            request.session['interaction_photo_length'] = interaction_photo_length

                        request.session['possible_photos_length'] = possible_photos_length


                        if photos_to_evaluate:

                            variavel_random = Evaluation.objects.filter(requirement_id=random_requirement_id, FinalEvaluation=-1)

                            available_photos = [photo for photo in photos_to_evaluate if photo.photo_id not in used_photos_ids]

                            number_interactions_value = min(number_interactions_value, interaction_photo_length,(len(available_photos) + number_interactions))
                            request.session['number_interactions_value'] = number_interactions_value

                            if available_photos:
                                random_photo = random.choice(available_photos)
                                random_photo_id = random_photo.photo_id

                           # photo_path = os.path.join('C:\\Users\\Joao_Bicho\\Desktop\\TESE\\Django_Fotos\\imagens_django\\imagens_site\\imagens_app\\static\\django_photos\\', random_photo.photo.url_photo)
                            photo_path= os.path.join('/django_photos/', random_photo.photo.url_photo)
                            print("PATHHHHH PARA A FOTO", photo_path)

                            context = {
                                'question': question,
                                'photo_path': photo_path,
                                'photo_id': random_photo_id,
                                'reverse_binary': reverse_binary,
                                'right_way': right_way,
                                'wrong_way': wrong_way,
                                'requirement_id': random_requirement_id,
                                'requirement_def': requirement_def,
                                'number_interactions': number_interactions,
                                'total_left': len(something_to_evaluate),
                                'photo_in_requirement': len(variavel_random)
                            }

                            verifier_first_time = 1

                            if verifier_second_time == 2:
                                verifier_second_time = 1

                            request.session['verifier_first_time'] = verifier_first_time
                            request.session['verifier_second_time'] = verifier_second_time

                            print("number_interactions_value: ", number_interactions_value)
                            print("number interactions:", number_interactions)
                            print("used_photos_ids", used_photos_ids)
                            print("used_requirements_ids", used_requirements_ids)
                            print("random_requirement_id", random_requirement_id)
                            print("random_photo_id", random_photo_id)

                            return render(request, 'imagens_app/avaliacao_teste.html', context)
                    else:

                        print("ENTREI NO ELSE GIGANTE PARA O LIMITE DE NUMERO DE REQUISITOS")
                        random_requirement = get_new_random_requirement(used_requirements_ids)
                        new_id = random_requirement.id_requirement
                        used_requirements_ids.append(new_id)
                        random_requirement_id = new_id
                        request.session['random_requirement_id'] = random_requirement_id
                        request.session['used_requirements_ids'] = used_requirements_ids
                        new_requirement_id_helper = 1
                        request.session['new_requirement_id_helper'] = new_requirement_id_helper

                        number_interactions = 0
                        used_photos_ids = []
                        request.session['number_interactions'] = number_interactions
                        request.session['used_photos_ids'] = used_photos_ids

                        number_interactions_value = 300
                        request.session['number_interactions_value'] = number_interactions_value

                        verifier_second_time = 2
                        request.session['verifier_second_time'] = verifier_second_time

                        interaction_photo_length = 0
                        request.session['interaction_photo_length'] = interaction_photo_length

                        if len(used_requirements_ids) == 2:

                            middle_time_variable = datetime.datetime.now()
                            request.session['middle_time_variable'] = middle_time_variable.isoformat()

                            return render(request, 'imagens_app/middle_page.html', {})

                end_time_variable = datetime.datetime.now()
                request.session['end_time_variable'] = end_time_variable.isoformat()
                use_timestamps(start_time_variable, middle_time_variable, end_time_variable)

                # Caso: Todas as fotos foram avaliadas, adicione lógica apropriada aqui
                return render(request, 'imagens_app/final_page.html')

            else:
                # Caso não haja nada para avaliar, retorne a resposta desejada
                return render(request, 'imagens_app/final_page.html')


    except KeyboardInterrupt:
        print("Server stopped.")



def get_new_random_requirement(used_requirements_ids):
    random_requirement = random.choice(Requirement.objects.all())
    random_requirement_id = random_requirement.id_requirement

    while random_requirement_id in used_requirements_ids:
        random_requirement = random.choice(Requirement.objects.all())
        random_requirement_id = random_requirement.id_requirement

    return random_requirement




def use_timestamps(start_time_variable, middle_time_variable, end_time_variable):

    timestamp_instance = Timestamp(
        start_time=start_time_variable,
        first_requirement_time=middle_time_variable,
        second_requirement_time=end_time_variable
    )

    timestamp_instance.save()

def submit_evaluation(request):
    data = json.loads(request.body)
    requirement_id = data.get('requirement_id')
    photo_id = data.get('photo_id')
    evaluation_value = data.get('evaluation')

    if photo_id and evaluation_value and requirement_id is not None:
        evaluation_value = int(evaluation_value)

        try:
            photo = Photo.objects.get(id_photo=photo_id)
            requirement = Requirement.objects.get(id_requirement=requirement_id)
            requirement_twelve = Requirement.objects.get(id_requirement="12")

            if photo and requirement:
                evaluation, created = Evaluation.objects.get_or_create(photo=photo, requirement=requirement)
                req_twelve_help, created_twelve = Evaluation.objects.get_or_create(photo=photo, requirement=requirement_twelve)

                evaluated_photo_1ev = evaluation.FirstEvaluation
                evaluated_photo_2ev = evaluation.SecondEvaluation
                evaluated_photo_3ev = evaluation.ThirdEvaluation

                if evaluated_photo_1ev == -1:
                    evaluation.FirstEvaluation = evaluation_value
                elif evaluated_photo_2ev == -1:
                    evaluation.SecondEvaluation = evaluation_value
                    if evaluated_photo_1ev == evaluation_value:
                        evaluation.FinalEvaluation = evaluation_value
                        if requirement_id == "10" and evaluation_value == 2:
                            req_twelve_help.FinalEvaluation = evaluation_value
                elif evaluated_photo_3ev == -1:
                    evaluation.ThirdEvaluation = evaluation_value
                    evaluation.FinalEvaluation = evaluation_value
                    if requirement_id == "10" and evaluation_value == 2:
                        req_twelve_help.FinalEvaluation = evaluation_value

                req_twelve_help.save()
                evaluation.save()


        except (Photo.DoesNotExist, Requirement.DoesNotExist):
            raise Exception('Erro: Foto ou requisito não encontrado.')

    return JsonResponse({'message': 'Avaliação enviada com sucesso.', 'requirement_id': requirement_id})



def start_app(request):


    first_interaction()

    issuer = config('ISSUER')
    redirect_uri = config('REDIRECT_URI')
    client_id = config('CLIENT_ID')

    return render(request, 'imagens_app/start_app.html',{'issuer': issuer, 'redirect_uri': redirect_uri, 'client_id': client_id})






def first_interaction():

    photos_directory = 'C:\\Users\\Joao_Bicho\\Desktop\\Fotos_ISCTE\\Novas_Fotos\\Merge'
    renamed_photos_directory = 'C:\\Users\\Joao_Bicho\\Desktop\\TESE\\Django_Fotos\\imagens_django\\imagens_site\\imagens_app\\static\\django_photos'

    #os.environ.setdefault("DJANGO_SETTINGS_MODULE", "imagens_site.settings")

    #import django
    #django.setup()


    if Photo.objects.count() == 0:
        used_numbers = set()
        for filename in os.listdir(photos_directory):
            if filename.endswith('.jpg'):

                shutil.copy2(os.path.join(photos_directory, filename),os.path.join(renamed_photos_directory, filename))

                photo = Photo(url_photo=filename)
                photo.save()

        print("Fotos renomeadas e inseridas na base de dados com sucesso.")


    else:
        print("A tabela Photo já contém registros. Nenhuma ação foi realizada.")




def fim_avaliacao(request):
    return render(request, 'imagens_app/final_page.html', {})

def meio_avaliacao(request):
    return render(request, 'imagens_app/middle_page.html', {})

def authenticated(request):

    keys_to_delete = [
        'number_interactions',
        'used_photos_ids',
        'used_requirements_ids',
        'random_requirement_id',
        'number_interactions_value',
        'verifier_first_time',
        'new_requirement_id_helper',
        'verifier_second_time',
        'session_id',
        'interaction_photo_length'
    ]

    for key in keys_to_delete:
        try:
            del request.session[key]
        except KeyError:
            # A chave não está presente em request.session
            pass

    session_id = str(uuid.uuid4())
    request.session['session_id'] = session_id
    return render(request, 'imagens_app/autenticado.html', {})




#############################################################################################################################











def login_david(request):

            issuer= config('ISSUER')
            redirect_uri= config('REDIRECT_URI')
            client_id= config('CLIENT_ID')
            return render(request, 'imagens_app/login.html', {'issuer': issuer, 'redirect_uri':redirect_uri, 'client_id':client_id})


def callback2(request):
    if request.method == "POST":
        return HttpResponseBadRequest("Method not supported")
    if "error" in request.GET:
        error_description = request.GET.get(
            "error_description", "An unknown error occurred."
        )
        try:
            messages.error(request, error_description)
        except MessageFailure:
            return HttpResponseServerError(error_description)
        return HttpResponseRedirect(reverse("login"))

    code = request.GET["code"]

    payload = {
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': config('REDIRECT_URI'),  # change this to your own redirect URI
        'client_id': config('CLIENT_ID'),
        'client_secret': config('CLIENT_SECRET')
    }
    response = requests.post(f'{config('ORG_URL')}/oauth2/{config('CLIENT_APP')}/v1/token', data=payload)

    access_token = response.json()['access_token']
    headers = {
        'Authorization': f'Bearer {access_token}',
        'Accept': 'application/json',
    }
    response = requests.get(f'{config('ORG_URL')}/oauth2/{config('CLIENT_APP')}/v1/userinfo', headers=headers)

    if response.ok:
        user_info = response.json()

        username = user_info.get('email')
        nome = user_info.get('name')
        id_user = user_info.get('sub')
        request.session['id'] = id_user
        request.session['nome'] = nome
        request.session['email'] = username

        user, created = User.objects.get_or_create(username=username, defaults={"email": username})

    if user is not None:
        return redirect('/authenticated')

    try:
        redirect_url = reverse('/')
    except NoReverseMatch:
        redirect_url = '/'

    return redirect(redirect_url)


LOGOUT_REDIRECT_URL = config('LOGOUT_REDIRECT_URL')





def logout2(request):
    # Django logout
    logout(request)

    # Build the Okta logout URL using the settings from OKTA_AUTH
    okta_domain = config("ORG_URL")
    client_id = config("CLIENT_ID")
    redirect_uri = config("REDIRECT_URI")  # Ensure this points to your desired post-logout destination

    # Construct the logout URL for Okta
    okta_logout_url = f"{okta_domain}/oauth2/default/v1/logout?client_id={client_id}&post_logout_redirect_uri={redirect_uri}"

    # Redirect to the Okta logout URL
    return redirect(okta_logout_url)






