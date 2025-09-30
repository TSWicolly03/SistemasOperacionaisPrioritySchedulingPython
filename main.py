class Process:
    def __init__(self, pid, arrival, burst, priority):
        this = self;
        this.pid = pid;
        this.arrival = arrival;
        this.burst = burst;
        this.priority = priority;
        this.remaining = burst;
        this.start = None;
        this.finish = None;

def cloneProcessos(lista):
    return [Process(p.pid, p.arrival, p.burst, p.priority) for p in lista];

def calcularMetricas(procs):
    resultados = {};
    for p in procs:
        turnaround = p.finish - p.arrival;
        waiting = turnaround - p.burst;
        resultados[p.pid] = {
            "waiting": waiting,
            "turnaround": turnaround,
            "finish": p.finish
        };
    return resultados;

def medias(resultados):
    n = len(resultados);
    avg_wait = sum(r["waiting"] for r in resultados.values()) / n;
    avg_turn = sum(r["turnaround"] for r in resultados.values()) / n;
    return avg_wait, avg_turn;

def formatarGantt(timeline):
    partes = [];
    for (s, e, pid) in timeline:
        partes.append(f"[{s}-{e}] {pid}");
    return " | ".join(partes);

# ------------------ PRIORITY NÃO-PREEMPTIVO ------------------
def priorityNaoPreemptivo(processos):
    procs = cloneProcessos(processos);
    t = 0;
    concluidos = 0;
    n = len(procs);
    timeline = [];

    while (concluidos < n):
        prontos = [p for p in procs if (p.arrival <= t) and (p.finish == None)];
        if (len(prontos) == 0):
            proximos = [p.arrival for p in procs if (p.finish == None)];
            prox_chegada = min(proximos);
            if (t < prox_chegada):
                timeline.append((t, prox_chegada, "IDLE"));
                t = prox_chegada;
            continue;

        prontos.sort(key=lambda p: (p.priority, p.arrival, p.pid));
        p = prontos[0];

        if (p.start == None):
            p.start = t;
        inicio = t;
        fim = t + p.remaining;
        p.remaining = 0;
        p.finish = fim;
        t = fim;
        concluidos += 1;
        timeline.append((inicio, fim, p.pid));

    resultados = calcularMetricas(procs);
    return timeline, resultados;

# ------------------ PRIORITY PREEMPTIVO ------------------
def priorityPreemptivo(processos):
    procs = cloneProcessos(processos);
    t = 0;
    concluidos = 0;
    n = len(procs);
    timeline = [];
    atual_pid = None;
    segmento_inicio = None;

    while (concluidos < n):
        prontos = [p for p in procs if (p.arrival <= t) and (p.remaining > 0)];
        if (len(prontos) == 0):
            proximos = [p.arrival for p in procs if (p.remaining > 0)];
            prox_chegada = min(proximos);
            if (atual_pid != None):
                timeline.append((segmento_inicio, t, atual_pid));
                atual_pid = None;
                segmento_inicio = None;
            timeline.append((t, prox_chegada, "IDLE"));
            t = prox_chegada;
            continue;

        prontos.sort(key=lambda p: (p.priority, p.arrival, p.pid));
        escolhido = prontos[0];

        if (atual_pid != escolhido.pid):
            if (atual_pid != None):
                timeline.append((segmento_inicio, t, atual_pid));
            atual_pid = escolhido.pid;
            segmento_inicio = t;
            if (escolhido.start == None):
                escolhido.start = t;

        escolhido.remaining -= 1;
        t += 1;
        if (escolhido.remaining == 0):
            escolhido.finish = t;
            concluidos += 1;

    if (atual_pid != None):
        timeline.append((segmento_inicio, t, atual_pid));

    # compactar segmentos consecutivos do mesmo PID (apenas estética)
    timeline_compacta = [];
    for (s, e, pid) in timeline:
        if (len(timeline_compacta) > 0 and timeline_compacta[-1][2] == pid and timeline_compacta[-1][1] == s):
            (s0, e0, pid0) = timeline_compacta[-1];
            timeline_compacta[-1] = (s0, e, pid0);
        else:
            timeline_compacta.append((s, e, pid));

    resultados = calcularMetricas(procs);
    return timeline_compacta, resultados;

# ------------------ IMPRESSÃO + ARQUIVO ------------------
def imprimirEGravar(titulo, timeline, resultados, arquivo="resultados_escalonamento.txt"):
    ordem = [pid for (_, _, pid) in timeline if pid != "IDLE"];
    gantt = formatarGantt(timeline);
    avg_w, avg_t = medias(resultados);

    print(titulo);
    print("Ordem de Execução: " + " -> ".join(ordem));
    print("Gantt: " + gantt);
    print("\nProcesso | Espera | Retorno | Conclusão");
    for pid in sorted(resultados.keys()):
        r = resultados[pid];
        print(f"{pid:>7} | {r['waiting']:>6} | {r['turnaround']:>7} | {r['finish']:>9}");
    print(f"\nTempo Médio de Espera: {avg_w:.2f}");
    print(f"Tempo Médio de Retorno: {avg_t:.2f}");
    print("-------\n");

    with open(arquivo, "a", encoding="utf-8") as f:
        f.write(titulo + "\n");
        f.write("Ordem de Execução: " + " -> ".join(ordem) + "\n");
        f.write("Gantt: " + gantt + "\n\n");
        f.write("Processo | Espera | Retorno | Conclusão\n");
        for pid in sorted(resultados.keys()):
            r = resultados[pid];
            f.write(f"{pid:>7} | {r['waiting']:>6} | {r['turnaround']:>7} | {r['finish']:>9}\n");
        f.write(f"\nTempo Médio de Espera: {avg_w:.2f}\n");
        f.write(f"Tempo Médio de Retorno: {avg_t:.2f}\n");
        f.write("-------\n\n");

# ------------------ EXEMPLO (5 processos) ------------------
if __name__ == "__main__":
    processos = [
        Process("P1", arrival=0,  burst=5, priority=2),
        Process("P2", arrival=2,  burst=3, priority=1),
        Process("P3", arrival=4,  burst=8, priority=3),
        Process("P4", arrival=5,  burst=6, priority=2),
        Process("P5", arrival=11, burst=8, priority=1),
    ];

    # Descomente para zerar o arquivo a cada execução:
    # open("resultados_escalonamento.txt", "w", encoding="utf-8").close();

    tl_np, res_np = priorityNaoPreemptivo(processos);
    imprimirEGravar("Priority Scheduling (Não-Preemptivo)", tl_np, res_np);

    tl_p, res_p = priorityPreemptivo(processos);
    imprimirEGravar("Priority Scheduling (Preemptivo)", tl_p, res_p);