from django.db import models
from accounts.models import User, UserProfile
from accounts.utils import send_notification
from datetime import time, datetime, date
from django.utils import timezone

# Create your models here.
class Vendor(models.Model):
    user = models.OneToOneField(User, related_name='user', on_delete=models.CASCADE)
    user_profile = models.OneToOneField(UserProfile, related_name='userprofile', on_delete=models.CASCADE)
    vendor_name = models.CharField(max_length=100)
    vendor_slug = models.SlugField(max_length=100, unique=True)
    vendor_license = models.ImageField(upload_to='vendor/license')
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.vendor_name


    def is_open(self):
        today = timezone.localdate().isoweekday()

        current_opening_hours = OpeningHour.objects.filter(
            vendor=self,
            day=today
        )

        current_time = timezone.localtime().time()

        for i in current_opening_hours:

            if i.is_closed:
                continue

            from_hour = (i.from_hour or '').strip()
            to_hour = (i.to_hour or '').strip()

            if not from_hour or not to_hour:
                continue

            start = datetime.strptime(
                from_hour, "%I:%M %p"
            ).time()

            end = datetime.strptime(
                to_hour, "%I:%M %p"
            ).time()

            if start <= end:
                if start <= current_time <= end:
                    return True
            else:
                if current_time >= start or current_time <= end:
                    return True

        return False

    def save(self, *args, **kwargs):
        if self.pk is not None:
            # update
            orig = Vendor.objects.get(pk=self.pk)
            if orig.is_approved != self.is_approved:
                mail_template = 'accounts/emails/admin_approval_email.html'
                context = {
                    'user': self.user,
                    'is_approved': self.is_approved
                }
                if self.is_approved == True:
                    # send notification in email
                    mail_subject = 'Congratulation! Your Restaurent has been approved.'
                    send_notification(mail_subject, mail_template, context)
                else:
                    # send notification in email
                    mail_subject = 'We are sorry! You are not eligible for publishing your food menu on our marketplace'
                    send_notification(mail_subject, mail_template, context)
        return super(Vendor, self).save(*args, **kwargs)


DAYS = [
    (1, "Monday"),
    (2, "Tuesday"),
    (3, "Wednesday"),
    (4, "Thursday"),
    (5, "Friday"),
    (6, "Saturday"),
    (7, "Sunday"),
]

HOUR_OF_DAY_24 = [(time(h, m).strftime('%I:%M %p'),time(h, m).strftime('%I:%M %p')) for h in range(0, 24) for m in (0, 30)]


class OpeningHour(models.Model):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    day = models.IntegerField(choices=DAYS)
    from_hour = models.CharField(choices=HOUR_OF_DAY_24, max_length=10, blank=True)
    to_hour = models.CharField(choices=HOUR_OF_DAY_24, max_length=10, blank=True)
    is_closed = models.BooleanField(default=False)


    class Meta:
        ordering = ('day', '-from_hour')
        unique_together = ('vendor','day', 'from_hour', 'to_hour')

    def __str__(self):
        return self.get_day_display()
