"""Erasing a student (2026-12-10): Settings' "Delete everything" reaches M11.

It called only M04, and every spoken answer the student agreed to keep stayed here, as a row and
as an audio file. These pin that the erase removes both, leaves another student's answers, and is
refused to anybody but the student and an admin.
"""

from __future__ import annotations

import uuid

from backend_M11_Voice_Engine import kept

from .conftest import admin, student
from .test_kept import OWNER, STRANGER, keep


def test_a_student_erases_every_kept_answer_and_its_file(client):
    mine, theirs = uuid.uuid4(), uuid.uuid4()
    turn, other_turn = uuid.uuid4(), uuid.uuid4()
    assert keep(client, mine, turn).status_code == 201
    assert keep(client, theirs, other_turn, who=STRANGER).status_code == 201
    assert kept.path_for(mine, turn).exists()

    response = client.delete(f"/v1/voice/candidate/{OWNER}", headers=student(OWNER))

    assert response.status_code == 200, response.text
    body = response.json()
    assert body["module"] == "M11"
    assert body["deleted"]["m11_kept_answer"] == 1
    assert not kept.path_for(mine, turn).exists(), "the audio file survived"
    assert kept.path_for(theirs, other_turn).exists(), "another student's answer went too"
    listed = client.get(f"/v1/voice/{mine}/audio", headers=admin()).json()
    assert listed == []


def test_nobody_else_may_erase_a_student(client):
    session, turn = uuid.uuid4(), uuid.uuid4()
    keep(client, session, turn)
    stranger = client.delete(f"/v1/voice/candidate/{OWNER}", headers=student(STRANGER))
    officer = client.delete(
        f"/v1/voice/candidate/{OWNER}",
        headers={"X-Role": "placement_officer", "X-Candidate-Id": "po-1"},
    )
    assert stranger.status_code == 403
    assert officer.status_code == 403
    assert kept.path_for(session, turn).exists()
