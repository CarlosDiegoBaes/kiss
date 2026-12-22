import random
from dataclasses import asdict, dataclass

Schedule = list[list[int]]


@dataclass(frozen=True)
class Job:
    id: int
    family: int
    release: int
    due: int
    weight: int
    durations: tuple[int, ...]


@dataclass(frozen=True)
class Case:
    jobs: tuple[Job, ...]
    machines: int
    changeover: int

    def data(self) -> dict[str, object]:
        return {
            "machines": self.machines,
            "changeover": self.changeover,
            "jobs": [asdict(job) for job in self.jobs],
        }


@dataclass(frozen=True)
class Score:
    objective: int
    weighted_tardiness: int
    makespan: int
    setup_time: int


def make_case(seed: int) -> Case:
    rng = random.Random(seed)
    jobs = []
    for job_id in range(24):
        family = rng.randrange(4)
        release = rng.randrange(0, 22)
        duration = rng.randrange(5, 17)
        durations = tuple(max(3, duration + rng.randrange(-4, 9)) for _ in range(4))
        jobs.append(
            Job(
                job_id,
                family,
                release,
                release + duration + rng.randrange(2, 40),
                rng.randrange(1, 6),
                durations,
            )
        )
    return Case(tuple(jobs), machines=4, changeover=6)


def validate(case: Case, candidate: object) -> Schedule:
    if not isinstance(candidate, dict) or set(candidate) != {"sequences"}:
        raise ValueError("Expected an object containing only sequences.")
    sequences = candidate["sequences"]
    if not isinstance(sequences, list) or len(sequences) != case.machines:
        raise ValueError(f"Expected exactly {case.machines} machine sequences.")
    schedule: Schedule = []
    seen: set[int] = set()
    known = {job.id for job in case.jobs}
    for sequence in sequences:
        if not isinstance(sequence, list):
            raise ValueError("Every machine sequence must be an array.")
        row: list[int] = []
        for job_id in sequence:
            if type(job_id) is not int or job_id not in known:
                raise ValueError("Unknown or non-integer job ID.")
            if job_id in seen:
                raise ValueError(f"Job {job_id} occurs more than once.")
            seen.add(job_id)
            row.append(job_id)
        schedule.append(row)
    if seen != known:
        raise ValueError(f"Missing jobs: {sorted(known - seen)}.")
    return schedule


def finish(
    case: Case, job: Job, machine: int, previous: int | None, end: int
) -> tuple[int, int]:
    setup = case.changeover if previous is not None and previous != job.family else 0
    return max(end, job.release) + setup + job.durations[machine], setup


def evaluate(case: Case, candidate: object) -> Score:
    schedule = validate(case, candidate)
    jobs = {job.id: job for job in case.jobs}
    tardiness = makespan = setup_time = 0
    for machine, row in enumerate(schedule):
        end = 0
        previous: int | None = None
        for job_id in row:
            job = jobs[job_id]
            end, setup = finish(case, job, machine, previous, end)
            previous = job.family
            setup_time += setup
            tardiness += job.weight * max(0, end - job.due)
        makespan = max(makespan, end)
    return Score(4 * tardiness + makespan + setup_time, tardiness, makespan, setup_time)


def greedy(case: Case) -> Schedule:
    schedule: Schedule = [[] for _ in range(case.machines)]
    ends = [0] * case.machines
    previous: list[int | None] = [None] * case.machines
    for job in sorted(case.jobs, key=lambda item: (item.due, -item.weight, item.id)):
        choices = [
            finish(case, job, machine, previous[machine], ends[machine])
            for machine in range(case.machines)
        ]
        machine = min(range(case.machines), key=lambda i: (choices[i][0], i))
        schedule[machine].append(job.id)
        ends[machine] = choices[machine][0]
        previous[machine] = job.family
    return schedule


def local_search(case: Case, steps: int = 5000) -> Schedule:
    rng = random.Random(0)
    best = greedy(case)
    score = evaluate(case, {"sequences": best}).objective
    for _ in range(steps):
        trial = [row.copy() for row in best]
        source = rng.choice([i for i, row in enumerate(trial) if row])
        target = rng.randrange(case.machines)
        job = trial[source].pop(rng.randrange(len(trial[source])))
        trial[target].insert(rng.randrange(len(trial[target]) + 1), job)
        result = evaluate(case, {"sequences": trial}).objective
        if result < score:
            best, score = trial, result
    return best
