import json
import sqlite3
import time
from typing import List, Optional, Dict, Any
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship

# Setup database
DB_PATH = Path(__file__).parent / "data" / "components.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Models
class Component(Base):
    __tablename__ = "components"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=True)
    part_number = Column(String, nullable=True)
    description = Column(String, nullable=True)
    
    category = Column(String, nullable=True, default="Uncategorized")
    footprint = Column(String, nullable=True)
    package = Column(String, nullable=True)
    
    quantity = Column(Integer, nullable=True)
    min_price = Column(Float, nullable=True)
    last_added = Column(DateTime, default=lambda: time.time())
    
    # Relationships
    electrical = relationship("Electrical", back_populates="component")
    location = relationship("Location", back_populates="component", uselist=False)

    def __repr__(self):
        return f"<Component {self.id}: {self.name} ({self.category})>"

class Electrical(Base):
    __tablename__ = "electrical"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    component_id = Column(Integer, ForeignKey("components.id"), nullable=False)
    
    param_type = Column(String, nullable=True)  # e.g., "voltage_max", "current_max"
    value = Column(Float, nullable=True)
    unit = Column(String, nullable=True)
    
    component = relationship("Component", back_populates="electrical")
    
    def __repr__(self):
        return f"<Electrical {self.component_id}: {self.param_type}={self.value} {self.unit}>"

class Location(Base):
    __tablename__ = "location"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    component_id = Column(Integer, ForeignKey("components.id", unique=True), nullable=False)
    
    workspace = Column(String, nullable=True)  # e.g., "Workbench A3"
    rack = Column(String, nullable=True)
    tray = Column(String, nullable=True)
    bin = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    
    component = relationship("Component", back_populates="location")
    
    def __repr__(self):
        return f"<Location {self.component_id}: workspace={self.workspace}>"

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic schemas
class ComponentCreate(BaseModel):
    name: Optional[str] = None
    part_number: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = "Uncategorized"
    footprint: Optional[str] = None
    package: Optional[str] = None
    quantity: Optional[int] = None
    min_price: Optional[float] = None

class ComponentUpdate(BaseModel):
    name: Optional[str] = None
    part_number: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    footprint: Optional[str] = None
    package: Optional[str] = None
    quantity: Optional[int] = None
    min_price: Optional[float] = None

class ElectricalItem(BaseModel):
    param_type: Optional[str] = "voltage_max"
    value: Optional[float] = None
    unit: Optional[str] = "V"

class LocationData(BaseModel):
    workspace: Optional[str] = None
    rack: Optional[str] = None
    tray: Optional[str] = None
    bin: Optional[str] = None
    notes: Optional[str] = None

class ComponentResponse(BaseModel):
    id: int
    name: Optional[str]
    part_number: Optional[str]
    category: str
    last_added: float

class ComponentDetailResponse(BaseModel):
    id: int
    name: Optional[str]
    part_number: Optional[str]
    description: Optional[str]
    category: str
    footprint: Optional[str]
    package: Optional[str]
    quantity: Optional[int]
    min_price: Optional[float]
    last_added: float
    electrical: List[Dict[str, Any]]
    location: Optional[Dict[str, str]]

app = FastAPI(title="Component Tracker API")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Health check
@app.get("/health")
def health_check():
    return {"status": "ok", "database": str(DB_PATH)}

# List all components with filters
@app.get("/components", response_model=List[ComponentResponse])
def list_components(
    search: str = Query("", description="Search in name, part_number, description"),
    category: str = Query("", description="Filter by category"),
    min_voltage: Optional[float] = Query(None, description="Filter by minimum voltage_max"),
    workspace: str = Query("", description="Filter by workspace location"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200)
):
    db = SessionLocal()
    try:
        offset = (page - 1) * page_size
        
        # Build query
        query = db.query(Component)
        
        # Text search
        if search:
            search_pattern = f"%{search}%"
            query = query.filter(
                (Component.name.ilike(search_pattern)) |
                (Component.part_number.ilike(search_pattern)) |
                (Component.description.ilike(search_pattern))
            )
        
        # Category filter
        if category:
            query = query.filter(Component.category.ilike(f"%{category}%"))
        
        # Location filter
        if workspace:
            loc_subq = db.query(Location.component_id).filter(
                Location.workspace.ilike(f"%{workspace}%")
            ).subquery()
            query = query.filter(Component.id.in_(loc_subq))
        
        # Voltage filter (via electrical table)
        if min_voltage is not None:
            elec_subq = db.query(Electrical.component_id).filter(
                Electrical.param_type == "voltage_max",
                Electrical.value >= min_voltage
            ).subquery()
            query = query.filter(Component.id.in_(elec_subq))
        
        # Apply pagination
        total = query.count()
        components = query.offset(offset).limit(page_size).all()
        
        # Build responses
        result = [
            ComponentResponse(
                id=c.id,
                name=c.name,
                part_number=c.part_number,
                category=c.category,
                last_added=float(c.last_added)
            )
            for c in components
        ]
        
        return {
            "components": result,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    finally:
        db.close()

# Get single component detail
@app.get("/components/{component_id}", response_model=ComponentDetailResponse)
def get_component(component_id: int):
    db = SessionLocal()
    try:
        component = db.query(Component).filter(Component.id == component_id).first()
        if not component:
            raise HTTPException(status_code=404, detail="Component not found")
        
        # Get electrical data
        electrical_data = [
            {
                "param_type": e.param_type,
                "value": e.value,
                "unit": e.unit
            }
            for e in db.query(Electrical).filter(Electrical.component_id == component_id).all()
        ]
        
        # Get location data
        location_data = None
        loc = db.query(Location).filter(Location.component_id == component_id).first()
        if loc:
            location_data = {
                "workspace": loc.workspace,
                "rack": loc.rack,
                "tray": loc.tray,
                "bin": loc.bin,
                "notes": loc.notes
            }
        
        return ComponentDetailResponse(
            id=component.id,
            name=component.name,
            part_number=component.part_number,
            description=component.description,
            category=component.category,
            footprint=component.footprint,
            package=component.package,
            quantity=component.quantity,
            min_price=component.min_price,
            last_added=float(component.last_added),
            electrical=electrical_data,
            location=location_data
        )
    finally:
        db.close()

# Create new component
@app.post("/components", response_model=ComponentResponse)
def create_component(data: ComponentCreate):
    db = SessionLocal()
    try:
        component = Component(
            name=data.name,
            part_number=data.part_number,
            description=data.description,
            category=data.category,
            footprint=data.footprint,
            package=data.package,
            quantity=data.quantity,
            min_price=data.min_price
        )
        db.add(component)
        db.commit()
        db.refresh(component)
        
        return ComponentResponse(
            id=component.id,
            name=component.name,
            part_number=component.part_number,
            category=component.category,
            last_added=float(component.last_added)
        )
    finally:
        db.close()

# Update component
@app.patch("/components/{component_id}", response_model=ComponentResponse)
def update_component(component_id: int, data: ComponentUpdate):
    db = SessionLocal()
    try:
        component = db.query(Component).filter(Component.id == component_id).first()
        if not component:
            raise HTTPException(status_code=404, detail="Component not found")
        
        update_dict = data.model_dump(exclude_unset=True)
        if update_dict:
            for key, value in update_dict.items():
                setattr(component, key, value)
        
        db.commit()
        db.refresh(component)
        
        return ComponentResponse(
            id=component.id,
            name=component.name,
            part_number=component.part_number,
            category=component.category,
            last_added=float(component.last_added)
        )
    finally:
        db.close()

# Delete component
@app.delete("/components/{component_id}")
def delete_component(component_id: int):
    db = SessionLocal()
    try:
        component = db.query(Component).filter(Component.id == component_id).first()
        if not component:
            raise HTTPException(status_code=404, detail="Component not found")
        
        db.delete(component)
        db.commit()
        return {"message": f"Component {component_id} deleted"}
    finally:
        db.close()

# Add electrical property
@app.post("/components/{component_id}/electrical", response_model=Dict[str, str])
def add_electrical(component_id: int, data: ElectricalItem):
    db = SessionLocal()
    try:
        component = db.query(Component).filter(Component.id == component_id).first()
        if not component:
            raise HTTPException(status_code=404, detail="Component not found")
        
        electrical = Electrical(
            component_id=component_id,
            param_type=data.param_type,
            value=data.value,
            unit=data.unit
        )
        db.add(electrical)
        db.commit()
        
        return {"message": f"Added {data.param_type}={data.value} {data.unit}"}
    finally:
        db.close()

# Set location
@app.post("/components/{component_id}/location", response_model=Dict[str, str])
def set_location(component_id: int, data: LocationData):
    db = SessionLocal()
    try:
        component = db.query(Component).filter(Component.id == component_id).first()
        if not component:
            raise HTTPException(status_code=404, detail="Component not found")
        
        loc, created = db.query(Location).filter(Location.component_id == component_id).first_or_none()
        
        if not created:
            # Update existing
            loc.workspace = data.workspace
            loc.rack = data.rack
            loc.tray = data.tray
            loc.bin = data.bin
            loc.notes = data.notes
        else:
            # Create new
            loc = Location(
                component_id=component_id,
                workspace=data.workspace,
                rack=data.rack,
                tray=data.tray,
                bin=data.bin,
                notes=data.notes
            )
            db.add(loc)
        
        db.commit()
        
        return {"message": "Location updated"}
    finally:
        db.close()

# Export all data as JSONL
@app.get("/export.jsonl")
def export_jsonl():
    db = SessionLocal()
    try:
        components = db.query(Component).all()
        result = []
        
        for c in components:
            electrical_data = [
                {"type": e.param_type, "value": e.value, "unit": e.unit}
                for e in db.query(Electrical).filter(Electrical.component_id == c.id).all()
            ]
            
            location_data = None
            loc = db.query(Location).filter(Location.component_id == c.id).first()
            if loc:
                location_data = {
                    "workspace": loc.workspace,
                    "rack": loc.rack,
                    "tray": loc.tray,
                    "bin": loc.bin,
                    "notes": loc.notes
                }
            
            record = {
                "component": {
                    "id": c.id,
                    "name": c.name,
                    "part_number": c.part_number,
                    "description": c.description,
                    "category": c.category,
                    "footprint": c.footprint,
                    "package": c.package,
                    "quantity": c.quantity,
                    "min_price": c.min_price,
                    "last_added": float(c.last_added)
                },
                "electrical": electrical_data,
                "location": location_data
            }
            result.append(record)
        
        return {
            "format": "JSONL",
            "count": len(result),
            "data": result
        }
    finally:
        db.close()

# Import from JSONL
@app.post("/import.jsonl")
def import_jsonl(data: Dict[str, Any]):
    """Import components from JSONL format.
    
    Expects:
    - data["data"]: list of dicts with "component", "electrical", "location" keys
    """
    db = SessionLocal()
    try:
        import_data = data.get("data", [])
        if not isinstance(import_data, list):
            raise HTTPException(status_code=400, detail="Expected 'data' field with a list")
        
        imported_count = 0
        skipped_count = 0
        
        for item in import_data:
            comp_data = item.get("component")
            if not comp_data:
                skipped_count += 1
                continue
            
            # Check if exists
            existing = db.query(Component).filter(
                Component.part_number == comp_data.get("part_number") or
                Component.name == comp_data.get("name")
            ).first()
            
            if existing:
                # Update existing
                for key, value in comp_data.items():
                    if key != "id":
                        setattr(existing, key, value)
                imported_count += 1
            else:
                # Create new
                component = Component(
                    name=comp_data.get("name"),
                    part_number=comp_data.get("part_number"),
                    description=comp_data.get("description"),
                    category=comp_data.get("category", "Uncategorized"),
                    footprint=comp_data.get("footprint"),
                    package=comp_data.get("package"),
                    quantity=comp_data.get("quantity"),
                    min_price=comp_data.get("min_price")
                )
                db.add(component)
                imported_count += 1
            
            # Import electrical
            electrical_data = item.get("electrical", [])
            for elec in electrical_data:
                electrical, _ = db.query(Electrical).filter(
                    Electrical.component_id == component.id,
                    Electrical.param_type == elec.get("type")
                ).first_or_none()
                
                if not electrical:
                    electrical = Electrical(
                        component_id=component.id,
                        param_type=elec.get("type"),
                        value=elec.get("value"),
                        unit=elec.get("unit")
                    )
                    db.add(electrical)
            
            # Import location
            location_data = item.get("location")
            if location_data:
                loc, _ = db.query(Location).filter(
                    Location.component_id == component.id
                ).first_or_none()
                
                if not loc:
                    loc = Location(
                        component_id=component.id,
                        workspace=location_data.get("workspace"),
                        rack=location_data.get("rack"),
                        tray=location_data.get("tray"),
                        bin=location_data.get("bin"),
                        notes=location_data.get("notes")
                    )
                    db.add(loc)
        
        db.commit()
        
        return {
            "imported": imported_count,
            "skipped": skipped_count,
            "total": len(import_data)
        }
    finally:
        db.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
