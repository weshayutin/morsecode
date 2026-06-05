from flask_wtf import FlaskForm
from wtforms import StringField, RadioField
from wtforms.validators import DataRequired


class AnswerForm(FlaskForm):
    answer = StringField("Answer", validators=[DataRequired()])


class MultipleChoiceForm(FlaskForm):
    answer = RadioField("Answer", validators=[DataRequired()])
