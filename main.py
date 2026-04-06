from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

engine = create_engine("sqlite:///Hospital.db", echo=False)
Base = declarative_base()
session = sessionmaker(bind=engine)


class Medico(Base):
    __tablename__ = "medicos"

    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    especialidade  = Column(String(100))

    atendimentos = relationship("atendimento", back_populates="medico", cascade="all, delete-orphan")

    def __repr__(self):
        return f'paciente(id={self.id}, nome={self.id})'
    

class Paciente(Base):
    __tablename__ = "pacientes"

    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    cpf  = Column(String(14), unique=True)

    atendimentos = relationship("atendimento", back_populates="paciente", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Paciente(id={self.id}, nome='{self.nome}')>"
    

class Atendimento(Base):
    __tablename__  = "atendimentos"

    id = Column(Integer, primary_key=True)
    data = Column(String(10), nullable=False)  
    diagnostico = Column(String(200))

    medico_id = Column(Integer, ForeignKey("medicos.id"),   nullable=False)
    paciente_id = Column(Integer, ForeignKey("pacientes.id"), nullable=False)

    medico = relationship("Medico",   back_populates="atendimentos")
    paciente = relationship("Paciente", back_populates="atendimentos")

    def __repr__(self):
        return f"Atendimento(data='{self.data}', medico_id={self.medico_id}, paciente_id={self.paciente_id})"
        

Base.metadata.create_all(engine)

