from graytorgb.drag_drop import chunk_paths, parse_drop_files


def test_parse_drop_files_handles_single_path() -> None:
    result = parse_drop_files(r'C:\images\r.png')

    assert result == [r'C:\images\r.png']


def test_parse_drop_files_handles_braced_paths_with_spaces() -> None:
    raw = r'{C:\images\red channel.png} {C:\images\green channel.png}'

    result = parse_drop_files(raw)

    assert result == [
        r'C:\images\red channel.png',
        r'C:\images\green channel.png',
    ]


def test_parse_drop_files_handles_newline_separated_paths() -> None:
    raw = 'C:\\images\\r.png\nC:\\images\\g.png\nC:\\images\\b.png'

    result = parse_drop_files(raw)

    assert result == [
        r'C:\images\r.png',
        r'C:\images\g.png',
        r'C:\images\b.png',
    ]


def test_chunk_paths_groups_only_complete_triplets() -> None:
    paths = ['1.png', '2.png', '3.png', '4.png', '5.png', '6.png', '7.png']

    groups = chunk_paths(paths, group_size=3)

    assert groups == [
        ['1.png', '2.png', '3.png'],
        ['4.png', '5.png', '6.png'],
    ]
