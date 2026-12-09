from datetime import date
#from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.core.files.storage import default_storage
from django.db import transaction
import csv

from posts.models import (
    Account,
    Candidate,
    Post,
)

from pathlib import Path
from django.conf import settings


class Command(BaseCommand):
    #def add_arguments(self, parser):
        #parser.add_argument('csv_file', type=str)

    def handle(self, *args, **options):
        #file_name = options['csv_file']
        file_path = settings.BASE_DIR / "posts" / "CSV_Data" / 'TwExtract-SenSusanCollins-20261109_235417.csv'

        records_to_create = []

        with open(file_path, mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            
            for row in reader:
                #we want to get or create account first to properly link the post's tweetAuthor foreign key
                obj, created = Account.objects.get_or_create(
                    # Fields used to check if the record already exists
                    handle=row['handle'],
                    # Fields used only if a new record is created
                    defaults={
                        'handle': row['handle'],
                        'username': row['username'],
                    },
                )

                #id,tweetText,tweetURL,type,tweetAuthor,handle,replyCount,quoteCount,retweetCount,likeCount,views,bookmarkCount,createdAt,allMediaURL,videoURL
                records_to_create.append(
                    Post(
                        id=int(row['id']),
                        tweetText=row['tweetText'].strip(),
                        tweetURL=row['tweetURL'].strip(),
                        type=row['type'].strip(),
                        handle=obj,  # Use the Account object we just got or created
                        replyCount=int(row['replyCount']),
                        quoteCount=int(row['quoteCount']),
                        retweetCount=int(row['retweetCount']),
                        likeCount=int(row['likeCount']),
                        views=int(row['views']),
                        bookmarkCount=int(row['bookmarkCount']),
                        createdAt=row['createdAt'].strip(),
                        allMediaURL=row['allMediaURL'].strip() if row['allMediaURL'] else None,
                        videoURL=row['videoURL'].strip() if row['videoURL'] else None,
                    )
                )

        # Inserts all rows in a single query
        Post.objects.bulk_create(records_to_create, batch_size=100)
        self.stdout.write(self.style.SUCCESS(f'Successfully imported {len(records_to_create)} records.'))

#TwExtract-SenSusanCollins-20261109_235417