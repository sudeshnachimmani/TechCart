
from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):

    rating = forms.IntegerField(
        min_value=1,
        max_value=5,
        error_messages={
            "min_value": "Rating must be at least 1.",
            "max_value": "Rating cannot exceed 5.",
            "invalid": "Please enter a valid rating.",
        }
    )

    comment = forms.CharField(
        widget=forms.Textarea(attrs={
            "rows": 3,
            "placeholder": "Write your review here..."
        }),
        min_length=3,
        error_messages={
            "min_length": "Your review must contain at least 3 characters."
        }
    )

    class Meta:
        model = Review
        fields = ["rating", "comment"]
