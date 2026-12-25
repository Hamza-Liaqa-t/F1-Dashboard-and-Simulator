from jobs import list_data_types

def test_get_race_data():
    race_data = list_data_types(9662)
    assert len(race_data) == 8
    for job in race_data:
        assert job.session_key == 9662