from django.db.models.aggregates import Count
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .exceptions import BadRequestException
from .models import Member, League
from .utils import send_message_to_queue


@api_view(['GET', 'POST'])
def members_view(request):
    if request.method == 'GET':
        return all_members()
    else:
        return create_member(request)


def all_members():
    members = Member.objects.all().values('id',
                                          'firstname',
                                          'lastname',
                                          'phone',
                                          'city',
                                          'email',
                                          'league__id',
                                          'league__name',
                                          'joined_date')

    return Response(list(members))


def create_member(request):
    data = request.data
    if 'firstname' not in data or 'lastname' not in data:
        raise BadRequestException('firstname and lastname must be present in create request')
    try:
        league = League.objects.get(id=data['league_id'])
    except League.DoesNotExist:
        raise BadRequestException("incorrect of league")

    member = Member.objects.create(
        firstname=data['firstname'],
        lastname=data['lastname'],
        phone=data.get('phone'),
        city=data.get('city', 'Brest'),
        email=data.get('email', 'test@gmail.com'),
        league=league
    )

    print(send_message_to_queue(member))

    return Response({
        'id': member.id,
        'firstname': member.firstname,
        'lastname': member.lastname,
        'phone': member.phone,
        'city': member.city,
        'email': member.email,
        'league_name': member.league.name,
        'league_id': member.league.id,
        'joined_date': member.joined_date
    }, content_type='application/json')


@api_view(['GET', 'PUT', 'DELETE'])
def member_actions(request, id):
    if request.method == 'GET':
        return details_member(id)
    elif request.method == 'PUT':
        return update_member(request, id)
    elif request.method == 'DELETE':
        return delete_member(id)
    else:
        raise BadRequestException("not allowed method")


def details_member(id):
    member = (Member.objects.select_related('league')
    .values('id', 'firstname', 'lastname', 'phone', 'city', 'email', 'league__id', 'league__name', 'joined_date').get(
        id=id))
    return Response(member)


def update_member(request, id):
    data = request.data

    try:
        league = League.objects.get(id=data['league__id'])
    except League.DoesNotExist:
        raise BadRequestException("incorrect of league")

    # Update returns number of rows affected
    Member.objects.filter(id=data['id']).update(firstname=data['firstname'],
                                                lastname=data['lastname'],
                                                phone=data['phone'],
                                                city=data['city'],
                                                email=data['email'],
                                                league=league
                                                )
    # Get the updated league
    member = Member.objects.values('id', 'firstname', 'lastname', 'phone', 'city', 'emaill', 'league__name',
                                   'joined_date').get(
        id=id)
    return Response(member)


def delete_member(id):
    try:
        member = Member.objects.get(id=id)
    except Member.DoesNotExist:
        raise BadRequestException("Member does not exist")
    member.delete()
    return Response(status=204)


@api_view(['GET', 'POST'])
def leagues_view(request):
    if request.method == 'GET':
        return all_leagues()
    else:
        return create_league(request)


def all_leagues():
    leagues = League.objects.annotate(member_count=Count('member')).values()
    return Response(list(leagues))


def create_league(request):
    data = request.data
    if 'name' not in data:
        raise BadRequestException('name must be present in create request')
    league = League.objects.create(name=data['name'])
    return Response({'id': league.id, 'name': league.name, 'created_date': league.created_date})


@api_view(['GET', 'PUT', 'DELETE'])
def league_view(request, id):
    if request.method == 'GET':
        return details_league(id)
    elif request.method == 'PUT':
        return update_league(request, id)
    elif request.method == 'DELETE':
        return delete_league(id)
    else:
        raise BadRequestException('Not allowed method')


def details_league(id):
    league = League.objects.values('id', 'name', 'created_date').get(id=id)
    members = list(
        Member.objects.filter(league_id=id).values('id', 'firstname', 'lastname', 'phone', 'joined_date'))
    league['members'] = members
    return Response(league)


def update_league(request, id):
    data = request.data
    if 'name' not in data:
        raise BadRequestException('name must be present in update request')
    League.objects.filter(id=id).update(name=data['name'])
    league = League.objects.values('id', 'name', 'created_date').get(id=id)
    return Response(league)


def delete_league(id):
    try:
        league = League.objects.get(id=id)
    except League.DoesNotExist:
        raise BadRequestException("League does not exist")
    league.delete()
    return Response(status=204)
