from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    DecimalField,
    IntegerField,
    SubmitField
)
from wtforms.validators import DataRequired
from wtforms import SelectField


from flask_wtf.file import FileField
from flask_wtf.file import FileAllowed

category = SelectField(
    "Category",
    coerce=int
)

class ProductForm(FlaskForm):

    name = StringField(
        "Name",
        validators=[DataRequired()]
    )

    description = TextAreaField("Description")

    price = DecimalField(
        "Price",
        validators=[DataRequired()]
    )

    stock = IntegerField("Stock")

    image = FileField(
        "Image",
        validators=[
            FileAllowed(
                ["jpg", "jpeg", "png", "webp"],
                "Images only!"
            )
        ]
    )

    submit = SubmitField("Save Product")