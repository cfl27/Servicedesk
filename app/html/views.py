from flask import render_template
from . import html


@html.route('/')
def index():
    return render_template('index.html')


@html.route('/incidents/<int:id>')
def incident(id):
    return render_template('incident.html', incident_id=id)