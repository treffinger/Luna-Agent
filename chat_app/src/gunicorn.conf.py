bind = "0.0.0.0:5000"
workers = 1
worker_class = "gthread"
threads = 32
graceful_timeout = 5


def post_worker_init(worker):
    import broker
    from main import dispatcher

    broker.subscribe(dispatcher.dispatch)
