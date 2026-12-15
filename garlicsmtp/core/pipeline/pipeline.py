# Copyright (c) 2026 Giuliano Signorelli
# SPDX-License-Identifier: AGPL-3.0-only
#
# See LICENSE for the full license terms.
# See NOTICE for additional terms under Section 7 of the AGPL.
# See COMMERCIAL-LICENSE.md for alternative licensing options.


class Pipeline:

    def __init__(self):

        self.stages = []

    def add(self, stage):

        self.stages.append(stage)

    def execute(self, context):
        try:
            for stage in self.stages:
                stage.process(context)

                if not context.accepted:
                    break

        except Exception:
            print("PIPELINE message processing failed")
            raise

        if context.accepted:
            print("PIPELINE message accepted")
        else:
            print("PIPELINE message rejected")

        return context
