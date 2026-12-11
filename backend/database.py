from sqlalchemy import create_engine, Column, Integer, Float, String
from sqlalchemy.orm import declarative_base
import os

engine = create_engine("sqlite:///data/components.db")
base = declarative_base()


class Capacitor(base):
    __tablename__ = "capacitors"

    component_id = Column(String, primary_key=True)
    quantity = Column(Integer)
    capacitor_type = Column(String)
    capacitance = Column(Float)
    voltage = Column(Float)
    package = Column(String)


class Resistor(base):
    __tablename__ = "resistors"

    component_id = Column(String, primary_key=True)
    quantity = Column(Integer)
    resistor_type = Column(String)
    resistance = Column(Float)
    power = Column(Float)
    package = Column(String)


class Inductor(base):
    __tablename__ = "inductors"

    component_id = Column(String, primary_key=True)
    quantity = Column(Integer)
    inductor_type = Column(String)
    inductance = Column(Float)
    current = Column(Float)
    resistance = Column(Float)
    width = Column(Float)
    length = Column(Float)
    package = Column(String)


class oscillator(base):
    __tablename__ = "oscillators"

    component_id = Column(String, primary_key=True)
    quantity = Column(Integer)
    oscillator_type = Column(String)
    frequency = Column(Float)
    capacitance = Column(Float)
    package = Column(String)


class Regulator(base):
    __tablename__ = "regulators"

    component_id = Column(String, primary_key=True)
    quantity = Column(Integer)
    regulator_type = Column(String)
    volage_in_min = Column(Float)
    volage_in_max = Column(Float)
    volage_out_min = Column(Float)
    volage_out_max = Column(Float)
    current_out = Column(Float)
    efficiency = Column(Float)
    package = Column(String)


if __name__ == "__main__":
    db_path = engine.url.database or ""
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    base.metadata.create_all(engine)
    print("Tables created successfully in", engine.url.database)
