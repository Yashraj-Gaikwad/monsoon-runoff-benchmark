"""Fetch only the CAMELS-IND archive members needed for this benchmark."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from http.client import IncompleteRead
from io import BytesIO
from pathlib import Path
import struct
from urllib.request import Request, urlopen
from urllib.error import URLError
from zipfile import ZipFile
import zlib


ARCHIVE = (
    "https://zenodo.org/records/14999580/files/"
    "CAMELS_IND_Catchments_Streamflow_Sufficient.zip"
)
SIZE = 178_141_731
BASE_FILES = (
    "attributes_csv/camels_ind_name.csv",
    "attributes_csv/camels_ind_topo.csv",
    "attributes_csv/camels_ind_anth.csv",
    "streamflow_timeseries/streamflow_observed.csv",
)


def get_range(start, stop):
    data = bytearray()
    for attempt in range(5):
        offset = start + len(data)
        url = f"{ARCHIVE}?download=1&bytes={offset}-{stop}&attempt={attempt}"
        expected_range = f"bytes {offset}-{stop}/{SIZE}"
        request = Request(url, headers={"Range": f"bytes={offset}-{stop}"})
        try:
            with urlopen(request, timeout=40) as response:
                if response.status != 206 or response.headers.get("Content-Range") != expected_range:
                    raise ValueError(f"Unexpected response for {expected_range}")
                data.extend(response.read(stop - offset + 1))
        except IncompleteRead as interrupted:
            data.extend(interrupted.partial)
        except (URLError, TimeoutError):
            if attempt == 4:
                raise
        if len(data) == stop - start + 1:
            return bytes(data)
    raise ValueError(f"Incomplete range {start}-{stop}")


def fetch(directory, members, index=None):
    directory.mkdir(parents=True, exist_ok=True)
    tail = index.read_bytes() if index else get_range(SIZE - 65536, SIZE - 1)
    with ZipFile(BytesIO(tail)) as central_directory:
        entries = central_directory.infolist()
        offsets = {entry.filename: entry.header_offset + SIZE - len(tail) for entry in entries}
        following = dict(zip(sorted(offsets.values()), sorted(offsets.values())[1:]))

        def extract(member):
            entry = central_directory.getinfo(member)
            destination = directory / Path(member).name
            if destination.exists() and zlib.crc32(destination.read_bytes()) == entry.CRC:
                return
            start = offsets[member]
            end = following.get(start, SIZE - len(tail)) - 1
            chunk = 700_000
            ranges = [(offset, min(offset + chunk - 1, end)) for offset in range(start, end + 1, chunk)]
            with ThreadPoolExecutor(max_workers=6) as pool:
                block = b"".join(pool.map(lambda bounds: get_range(*bounds), ranges))
            name_length, extra_length = struct.unpack_from("<HH", block, 26)
            data_start = 30 + name_length + extra_length
            data = zlib.decompress(block[data_start:data_start + entry.compress_size], -15)
            if len(data) != entry.file_size or zlib.crc32(data) != entry.CRC:
                raise ValueError(f"Archive integrity check failed for {member}")
            destination.write_bytes(data)
            print(f"Verified {member}", flush=True)

        with ThreadPoolExecutor(max_workers=5) as pool:
            list(pool.map(extract, members))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--zip-index", type=Path, help="Optional cached last 65,536 bytes")
    parser.add_argument("gauges", nargs="*")
    args = parser.parse_intermixed_args()
    members = tuple(f"catchment_mean_forcings/{gauge}.csv" for gauge in args.gauges)
    fetch(args.directory, members or BASE_FILES, args.zip_index)
