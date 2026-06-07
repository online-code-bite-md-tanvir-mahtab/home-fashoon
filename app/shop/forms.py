from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    SubmitField
)
from wtforms.validators import DataRequired
from wtforms import (
    SelectField,
    TextAreaField
)

class CheckoutForm(FlaskForm):

    customer_name = StringField(
        "Full Name",
        validators=[DataRequired()]
    )

    phone = StringField(
        "Phone",
        validators=[DataRequired()]
    )

    address = TextAreaField(
        "Address",
        validators=[DataRequired()]
    )

    submit = SubmitField(
        "Place Order"
    )
    
    
class ReviewForm(FlaskForm):

    rating = SelectField(
        "Rating",
        choices=[
            (1,"1 Star"),
            (2,"2 Stars"),
            (3,"3 Stars"),
            (4,"4 Stars"),
            (5,"5 Stars")
        ],
        coerce=int
    )

    comment = TextAreaField(
        "Comment"
    )

    submit = SubmitField(
        "Submit Review"
    )