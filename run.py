import os
import click
from dotenv import load_dotenv
from app import create_app, db
from app.seed import seed_demo_data

load_dotenv()
app = create_app()

@app.cli.command("init-db")
def init_db():
    db.create_all()
    click.echo("Base de datos creada.")

@app.cli.command("seed-demo")
def seed_demo():
    db.create_all()
    seed_demo_data()
    click.echo("Datos de demostración creados.")
