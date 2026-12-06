import subprocess
import sys
import time
import signal


def main():
    processes = []

    try:
        print("Iniciando backend...")
        backend = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "src.api.main:app",
                "--reload"
            ],
            cwd="backend"
        )
        processes.append(backend)

        time.sleep(2)

        print("Iniciando frontend...")
        frontend = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "http.server",
                "5500"
            ],
            cwd="frontend"
        )
        processes.append(frontend)

        print("\n================================")
        print("  Jogo de Damas iniciado!")
        print("================================")
        print("Frontend: http://localhost:5500")
        print("Backend:  http://localhost:8000")
        print("API Docs: http://localhost:8000/docs")
        print("\nPressione CTRL+C para encerrar.\n")

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nEncerrando servidores...")

    finally:
        for process in processes:
            process.terminate()

        for process in processes:
            process.wait()

        print("Servidores encerrados.")


if __name__ == "__main__":
    main()
