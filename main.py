from sqlalchemy import create_engine, Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import date

engine = create_engine("sqlite:///Hospital.db", echo=False)
Base = declarative_base()
Session = sessionmaker(bind=engine)


class Medico(Base):
    __tablename__ = "medicos"

    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    especialidade  = Column(String(100))

    atendimentos = relationship("Atendimento", back_populates="medico", cascade="all, delete-orphan")

    def __repr__(self):
        return f'paciente(id={self.id}, nome={self.nome})'
    
  
class Paciente(Base):
    __tablename__ = "pacientes"

    id = Column(Integer, primary_key=True)
    nome = Column(String(100), nullable=False)
    cpf  = Column(String(14), unique=True)

    atendimentos = relationship("Atendimento", back_populates="paciente", cascade="all, delete-orphan")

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

# Criando o CRUD 


# Create

def create():
    with Session() as session:
        try:
            dr_pedro = Medico(nome="Pedro Santos", especialidade="neurocirurgiao")
            dra_ana = Medico(nome="Ana Clara", especialidade="pediatra")
            dr_felipe = Medico(nome="Felipe Abrel", especialidade="cardiologista")
            
            # Pacientes
            tobias = Paciente(nome="Tobias Matias", cpf="333.333.333.33")
            joao = Paciente(nome="Joao Mario", cpf="222.222.222.22")
            cleber = Paciente(nome="Cleber Henrique", cpf="111.111.111.11")

            session.add_all([dr_pedro, dra_ana, dr_felipe, tobias, joao, cleber])
            session.flush()

            session.add_all([
                Atendimento(medico=dr_pedro,paciente=joao,data=date(2025, 1, 10),diagnostico="Hipertensão leve"),
                Atendimento(medico=dra_ana,paciente=cleber,data=date(2025, 3, 24),diagnostico="Diabetes"),
                Atendimento(medico=dr_felipe,paciente=tobias,data=date(2026, 7, 26),diagnostico="Pedra no rim")
            ])

            session.commit()
            print("Dados inseridos no banco com sucesso")

        except Exception as erro:
            session.rollback()
            print(f"Erro: {erro}")

#create()


def listar():
    with Session() as session:
        try:
            # Histórico de um paciente: navega paciente → atendimentos → médico
            print("Histórico do João:")
            joao = session.query(Paciente).filter_by(nome="Joao Mario").first()
            for atend in joao.atendimentos:
                print(f"  {atend.data} | Dr(a): {atend.medico.nome} | {atend.diagnostico}")

            # Agenda de um médico: navega médico → atendimentos → paciente
            print("\nAtendimentos da Dra. Ana Silva:")
            dra = session.query(Medico).filter_by(nome="Ana Clara").first()
            for atend in dra.atendimentos:
                print(f"  {atend.data} | Paciente: {atend.paciente.nome} | {atend.diagnostico}")

            # Listando todos os atendimentos diretamente
            print("\nTodos os atendimentos:")
            for atend in session.query(Atendimento).all():
                print(f"  {atend.data} | {atend.medico.nome} → {atend.paciente.nome} | {atend.diagnostico}")

        except Exception as erro:
            session.rollback()
            print(f"Erro: {erro}")

#listar()

def update():
    with Session() as session:
        try:
            
            atualizar_nome = input("Digite o nome do paciente: ").capitalize()
            buscar_paciente = session.query(Paciente).filter_by(nome=atualizar_nome).first()
            if not buscar_paciente:
                print("Paciente não encontrado.")
                return
            buscar_medico = input(f"Digite o nome do Médico atual de {buscar_paciente.nome}: ").capitalize()
            _atual = session.query(Medico).filter_by(nome=buscar_medico).first()
            if not _atual:
                print("Médico atual não encontrado.")
                return
            buscar_medico_novo = input("Digite o nome do Médico para transferir: ").capitalize()
            novo_medico = session.query(Medico).filter_by(nome=buscar_medico_novo).first()
            if not novo_medico:
                print("Novo médico não encontrado.")
                return
            for atend in buscar_paciente.atendimentos:
                if atend.medico_id == _atual.id:
                    atend.medico = novo_medico
            session.commit()
            print("Médico atualizado com sucesso!")
        except Exception as erro:
            session.rollback()
            print(f"Erro: {erro}")

update()