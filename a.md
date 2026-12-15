# -*- coding: utf-8 -*-
import dataiku
import pandas as pd, numpy as np
from dataiku import pandasutils as pdu

# Read recipe inputs
EDW_AGENT_CATALOG = dataiku.Dataset("EDW_AGENT_CATALOG")
EDW_AGENT_CATALOG_df = EDW_AGENT_CATALOG.get_dataframe()


# Compute recipe outputs from inputs
# TODO: Replace this part by your actual code that computes the output, as a Pandas dataframe
# NB: DSS also supports other kinds of APIs for reading and writing data. Please see doc.

EDW_CATALOG_df = EDW_AGENT_CATALOG_df # For this sample code, simply copy input to output


# Write recipe outputs
EDW_CATALOG = dataiku.Dataset("EDW_CATALOG")
EDW_CATALOG.write_with_schema(EDW_CATALOG_df)
