{#
    Returns the column if it exists in the relation, otherwise a typed null.
    dlt only creates __v_text columns when a source value has the wrong type,
    so they are missing when the data is clean.
#}
{% macro optional_column(relation, column_name, data_type='varchar') -%}
    {%- if execute -%}
        {%- set columns = adapter.get_columns_in_relation(relation) | map(attribute='name') | map('lower') | list -%}
    {%- else -%}
        {%- set columns = [] -%}
    {%- endif -%}
    {%- if column_name | lower in columns -%}
        {{ column_name }}
    {%- else -%}
        cast(null as {{ data_type }})
    {%- endif -%}
{%- endmacro %}
