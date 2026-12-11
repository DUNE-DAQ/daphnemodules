#!/usr/bin/env python3

import conffwk
import json

import re

def extract_all_daphne_conf(oksfile:str, objects : list[str]|None ) -> None:

    db = conffwk.Configuration("oksconflibs:" + oksfile)

    if not objects:
        objects = [conf.id for conf in db.get_dals("DaphneConf")]
        print("Extracting all objects:", objects)
    
    for object_name in objects:
        json_file = f"{object_name}.json"
        extract_daphne_conf(db, object_name, json_file)


def extract_daphne_conf(db: conffwk.Configuration, object_name:str, json_file:str):

    conf = db.get_dal("DaphneConf", object_name)
    boards = conf.boards

    key_regex = re.compile(r"^.+-daphne-(.+)-conf$")

    result = {}
    for entry in boards:
        board = entry.conf

        match = key_regex.match(board.id)
        if not match:
            raise ValueError(f"Board wkth id {board.id} does not match expected pattern")

        key = match.group(1)

        # get the channels
        channels = board.active_channels
        channel_ids = [c.channel_id for c in channels]
        channel_gains = [c.gain for c in channels]
        channel_offsets = [c.offset for c in channels]
        channel_trims = [c.trim for c in channels]  

        # get the AFEs
        afes = board.active_afes
        afe_ids = [a.afe_id for a in afes]
        afe_attenuators = [a.attenuator for a in afes]
        afe_biases = [a.v_bias for a in afes]



        block = { "bias_ctrl" : board.bias_ctrl,
                  "self_trigger_threshold" : board.self_trigger_threshold,
                    "full_stream_channels" : board.full_stream_channels,
                    "self_trigger_xcorr" : board.self_trigger_xcorr,
                    "tp_conf" : board.tp_conf,
                    "compensator" : board.compensator,
                    "inverter" : board.inverter,
                    "detector_id" : board.detector_id,
                    "crate_id" : board.crate_id,
                    "slot_id" : board.slot_id,
                    "ip" : board.address,
                    "channel_analog_conf" : { "ids" : channel_ids,
                                              "gains" : channel_gains,
                                              "offsets" : channel_offsets,
                                              "trims" : channel_trims
                                            },
                    "afes" : { "ids" : afe_ids,
                               "attenuators" : afe_attenuators,
                               "v_biases" : afe_biases,
                                "adcs" : { "resolution" : [a.adc.low_resolution for a in afes],
                                          "output_format" : [a.adc.output_offset_binary for a in afes],
                                          "SB_first" : [a.adc.MSB_first for a in afes] },
                                "lnas" : { "clamp" : [a.lna.clamp for a in afes],
                                            "integrator_disable" : [a.lna.integrator_disable for a in afes],
                                            "gain" : [a.lna.gain for a in afes] },
                                "pgas" : { "lpf_cut_frequency" : [a.pga.lpf_cut_frequency for a in afes],
                                            "integrator_disable" : [a.pga.integrator_disable for a in afes],
                                            "gain" : [a.pga.gain for a in afes] } 
                             }
                }
        result[key] = block

    with open(json_file, 'w') as file:
        json.dump(result, file, indent=4)



