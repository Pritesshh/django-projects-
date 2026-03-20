from django.core.management.base import BaseCommand
from core.models import Achievement


class Command(BaseCommand):
    help = 'Seed default achievements and data'

    def handle(self, *args, **options):
        achievements = [
            {
                'key': 'first_workout',
                'title': 'First Workout',
                'description': 'Complete your first workout session.',
                'icon': '🏋️',
                'threshold': 1,
            },
            {
                'key': 'ten_workouts',
                'title': 'Getting Strong',
                'description': 'Complete 10 workout sessions.',
                'icon': '💪',
                'threshold': 10,
            },
            {
                'key': 'twenty_five_workouts',
                'title': 'Quarter Century',
                'description': 'Complete 25 workout sessions.',
                'icon': '🔥',
                'threshold': 25,
            },
            {
                'key': 'fifty_workouts',
                'title': 'Half Century',
                'description': 'Complete 50 workout sessions.',
                'icon': '⭐',
                'threshold': 50,
            },
            {
                'key': 'hundred_workouts',
                'title': 'Century Club',
                'description': 'Complete 100 workout sessions.',
                'icon': '🏅',
                'threshold': 100,
            },
            {
                'key': 'streak_3',
                'title': 'Three-peat',
                'description': 'Achieve a 3-day workout streak.',
                'icon': '🔥',
                'threshold': 3,
            },
            {
                'key': 'streak_7',
                'title': 'Week Warrior',
                'description': 'Achieve a 7-day workout streak.',
                'icon': '⚡',
                'threshold': 7,
            },
            {
                'key': 'streak_14',
                'title': 'Fortnight Fighter',
                'description': 'Achieve a 14-day workout streak.',
                'icon': '🌟',
                'threshold': 14,
            },
            {
                'key': 'streak_30',
                'title': 'Monthly Machine',
                'description': 'Achieve a 30-day workout streak.',
                'icon': '👑',
                'threshold': 30,
            },
            {
                'key': 'volume_500',
                'title': 'Volume Starter',
                'description': 'Lift a total volume of 500 kg.',
                'icon': '🏗️',
                'threshold': 500,
            },
            {
                'key': 'volume_1000',
                'title': 'Ton Lifter',
                'description': 'Lift a total volume of 1,000 kg.',
                'icon': '🏋️‍♂️',
                'threshold': 1000,
            },
            {
                'key': 'volume_5000',
                'title': 'Heavy Hitter',
                'description': 'Lift a total volume of 5,000 kg.',
                'icon': '💎',
                'threshold': 5000,
            },
            {
                'key': 'volume_10000',
                'title': 'Iron Legend',
                'description': 'Lift a total volume of 10,000 kg.',
                'icon': '🦾',
                'threshold': 10000,
            },
            {
                'key': 'habits_3_today',
                'title': 'Habit Starter',
                'description': 'Complete 3 habits in a single day.',
                'icon': '✅',
                'threshold': 3,
            },
            {
                'key': 'habits_5_today',
                'title': 'Habit Master',
                'description': 'Complete 5 habits in a single day.',
                'icon': '🎯',
                'threshold': 5,
            },
            {
                'key': 'first_habit',
                'title': 'Building Blocks',
                'description': 'Create your first habit.',
                'icon': '🧱',
                'threshold': 1,
            },
            {
                'key': 'five_exercises',
                'title': 'Exercise Explorer',
                'description': 'Add 5 exercises to your library.',
                'icon': '📚',
                'threshold': 5,
            },
            {
                'key': 'ten_exercises',
                'title': 'Exercise Scholar',
                'description': 'Add 10 exercises to your library.',
                'icon': '🎓',
                'threshold': 10,
            },
        ]

        created_count = 0
        for ach_data in achievements:
            obj, created = Achievement.objects.get_or_create(
                key=ach_data['key'],
                defaults={
                    'title': ach_data['title'],
                    'description': ach_data['description'],
                    'icon': ach_data['icon'],
                    'threshold': ach_data['threshold'],
                }
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'Seeded {created_count} new achievements (total: {Achievement.objects.count()})'
        ))