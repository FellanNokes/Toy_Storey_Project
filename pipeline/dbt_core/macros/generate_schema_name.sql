{% macro generate_schema_name(custom_schema_name, node) -%}
    {#- Schemas are named as in the model config (staging, warehouse, marts).
        In CI they get a ci_ prefix, so a pull request never overwrites the shared schemas. -#}
    {%- set schema = custom_schema_name | trim if custom_schema_name is not none else target.schema -%}
    {%- if target.name == 'ci' -%}
        ci_{{ schema }}
    {%- else -%}
        {{ schema }}
    {%- endif -%}
{%- endmacro %}
