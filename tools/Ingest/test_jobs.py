from datetime import datetime, timedelta

from jobs import contains, file_name, list_data_types, list_location_jobs, list_window_jobs, url_for

START = datetime(2024, 1, 1)


def after(seconds):
    return START + timedelta(seconds=seconds)


def test_get_race_data():
    race_data = list_data_types(9662)
    assert len(race_data) == 8
    for job in race_data:
        assert job.session_key == 9662


def test_one_location_job_per_driver():
    location_jobs = list_location_jobs(9662, [4, 81])
    assert len(location_jobs) == 2
    assert location_jobs[0].driver_number == 4
    assert location_jobs[1].driver_number == 81


def test_shared_edge_belongs_to_one_window():
    first, second = list_window_jobs(9662, 81, START, after(16), 8)
    assert contains(first, after(0))
    assert not contains(first, after(8))
    assert contains(second, after(8))
    assert contains(second, after(16))


def test_left_over_time_makes_a_short_last_window():
    windows = list_window_jobs(9662, 81, START, after(24), 10)
    lengths = [(job.end - job.start).total_seconds() for job in windows]
    assert lengths == [10, 10, 4]


def test_url_leaves_out_the_end_except_in_the_last_window():
    first, second = list_window_jobs(9662, 81, START, after(16), 8)
    assert "date>=2024-01-01T00:00:00&date<2024-01-01T00:00:08" in url_for(first)
    assert "date<=2024-01-01T00:00:16" in url_for(second)


def test_every_job_has_its_own_file_name():
    jobs = (list_data_types(9662) + list_location_jobs(9662, [4, 81])
            + list_window_jobs(9662, 81, START, after(16), 8))
    names = [file_name(job) for job in jobs]
    assert len(set(names)) == len(jobs)
    assert ":" not in "".join(names)
