from sqlalchemy import create_engine, inspect, Column, Integer, Float, String
from sqlalchemy.orm import declarative_base, sessionmaker
import os

engine = create_engine("sqlite:///data/components.db")
base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()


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


# --- Add component entries to tables ---


def add_capacitor(
    component_id, quantity, capacitor_type="", capacitance=0.0, voltage=0.0, package=""
):
    """Add a capacitor entry.

    Args:
        component_id: Unique identifier for the component.
        quantity: Number of capacitors.
        capacitor_type: e.g., 'ceramic', 'electrolytic', 'tantalum'.
        capacitance: Capacitance value in miro Farads (uF).
        voltage: Rated voltage in volts.
        package: Package type (e.g., '0603', '1206').

    Returns:
        Capacitor instance.
    """
    cap = Capacitor(
        component_id=component_id,
        quantity=quantity,
        capacitor_type=capacitor_type,
        capacitance=capacitance,
        voltage=voltage,
        package=package,
    )
    session.add(cap)
    session.flush()
    return cap


def add_resistor(
    component_id, quantity, resistor_type="", resistance=0.0, power=0.0, package=""
):
    """Add a resistor entry.

    Args:
        component_id: Unique identifier for the component.
        quantity: Number of resistors.
        resistor_type: e.g., 'carbon film', 'metal film', 'SMD'.
        resistance: Resistance in Ohms.
        power: Power rating in Watts.
        package: Package type (e.g., '0603', '0805').

    Returns:
        Resistor instance.
    """
    res = Resistor(
        component_id=component_id,
        quantity=quantity,
        resistor_type=resistor_type,
        resistance=resistance,
        power=power,
        package=package,
    )
    session.add(res)
    session.flush()
    return res


def add_inductor(
    component_id,
    quantity,
    inductor_type="",
    inductance=0.0,
    current=0.0,
    resistance=0.0,
    width=0.0,
    length=0.0,
    package="",
):
    """Add an inductor entry.

    Args:
        component_id: Unique identifier for the component.
        quantity: Number of inductors.
        inductor_type: e.g., 'SMD', 'through hole', 'power'.
        inductance: Inductance in Henries.
        current: Saturation current in Amps.
        resistance: DC resistance in Ohms.
        width, length: Physical dimensions in mm.
        package: Package type.

    Returns:
        Inductor instance.
    """
    ind = Inductor(
        component_id=component_id,
        quantity=quantity,
        inductor_type=inductor_type,
        inductance=inductance,
        current=current,
        resistance=resistance,
        width=width,
        length=length,
        package=package,
    )
    session.add(ind)
    session.flush()
    return ind


def add_oscillator(
    component_id,
    quantity,
    oscillator_type="",
    frequency=0.0,
    capacitance=0.0,
    package="",
):
    """Add an oscillator entry.

    Args:
        component_id: Unique identifier for the component.
        quantity: Number of oscillators.
        oscillator_type: e.g., 'crystal', 'ceramic resonator', 'SMD'.
        frequency: Operating frequency in Hz.
        capacitance: Load capacitance in Farads.
        package: Package type.

    Returns:
        Oscillator instance.
    """
    osc = oscillator(
        component_id=component_id,
        quantity=quantity,
        oscillator_type=oscillator_type,
        frequency=frequency,
        capacitance=capacitance,
        package=package,
    )
    session.add(osc)
    session.flush()
    return osc


def add_regulator(
    component_id,
    quantity,
    regulator_type="",
    volage_in_min=0.0,
    volage_in_max=0.0,
    volage_out_min=0.0,
    volage_out_max=0.0,
    current_out=0.0,
    efficiency=0.0,
    package="",
):
    """Add a regulator entry.

    Args:
        component_id: Unique identifier for the component.
        quantity: Number of regulators.
        regulator_type: e.g., 'LDO', 'Buck', 'Boost', 'Buck-Boost'.
        volage_in_min: Minimum input voltage.
        volage_in_max: Maximum input voltage.
        volage_out_min: Minimum output voltage.
        volage_out_max: Maximum output voltage.
        current_out: Output current in Amps.
        efficiency: Efficiency as decimal (0.0-1.0).
        package: Package type.

    Returns:
        Regulator instance.
    """
    reg = Regulator(
        component_id=component_id,
        quantity=quantity,
        regulator_type=regulator_type,
        volage_in_min=volage_in_min,
        volage_in_max=volage_in_max,
        volage_out_min=volage_out_min,
        volage_out_max=volage_out_max,
        current_out=current_out,
        efficiency=efficiency,
        package=package,
    )
    session.add(reg)
    session.flush()
    return reg


# --- Add component entries to tables ---

if __name__ == "__main__":
    db_path = engine.url.database or ""
    db_dir = os.path.dirname(db_path)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)

    base.metadata.create_all(engine)
    print("Tables created successfully in", engine.url.database)
