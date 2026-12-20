from threading import Event

from supervisor import Supervisor

supervisor = Supervisor()
supervisor.start()

Event().wait()
