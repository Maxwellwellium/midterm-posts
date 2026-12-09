import uuid

from django.db import models
from localflavor.us.models import USStateField
from django.db.models import Q, F

# Create your models here.
#id,tweetText,tweetURL,type,tweetAuthor,handle,replyCount,quoteCount,retweetCount,likeCount,views,bookmarkCount,createdAt,allMediaURL,videoURL

TWEET_TYPE_CHOICES = [
    ("Tweet", "Tweet"),
    ("Retweet", "Retweet"),
    # ("Reply", "Reply"), #this is also an option, however the webscraped CSVs have filtered out replies
]

POLITICAL_PARTY_CHOICES = [
    ("D", "Democrat"),
    ("R", "Republican"),
    ("I", "Independent"),
    # ("I", "Independent"), #update for other parties involved
]

class Account(models.Model):
    handle = models.CharField(primary_key=True, max_length=32) #twitter handle length is 15 characters, but we can use 32 to be safe
    username = models.CharField(max_length=64)

    def __str__(self):
            return "<Profile handle={} username={}>".format(
                self.handle, self.username
            )

class Candidate(Account):
    #inheirits from Account, but is stored in its own table
    #store other information related to candidate here, this information has been requested by the Political Science dept
    #race
    #state = USStateField()
    political_party = models.CharField(max_length=32, choices=POLITICAL_PARTY_CHOICES)


class Post(models.Model):
    id = models.PositiveBigIntegerField(primary_key=True, editable=False)
    tweetText = models.TextField() #use TextField for longer text content than CharField
    type = models.CharField(max_length=100, choices=TWEET_TYPE_CHOICES)
    # POST (N) --Written By-- (1, total) ACCOUNT
    handle = models.ForeignKey(Candidate, on_delete=models.PROTECT) #both tweetAuthor and handle point to the same Candidate, handle is more reliable
    
    #Analytics data
    replyCount = models.IntegerField()
    quoteCount = models.IntegerField()
    retweetCount = models.IntegerField()
    likeCount = models.IntegerField()
    views = models.IntegerField()
    bookmarkCount = models.IntegerField()

    createdAt = models.DateTimeField()

    #URLS
    tweetURL = models.URLField()
    allMediaURL = models.JSONField(null=True, blank=True) #multiple images can be attached so we store them as a JSON field and not a URL field
    videoURL = models.JSONField(null=True, blank=True) #multiple videos are possible too

    @property
    def tweetAuthor(self):
        return self.handle.username #deriving the property instead of defining to avoid redundancy


    class Meta:
        db_table = "post"
        constraints = [
            models.CheckConstraint(
                condition= Q(handle__isnull=False),
                name="post_has_author",
            ),
        ]

    def __str__(self):
        return "<Post id={} author={} date={}>".format(
            self.id, self.handle, self.createdAt
        )
