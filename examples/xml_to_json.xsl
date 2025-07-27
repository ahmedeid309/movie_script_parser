<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
  <xsl:output method="text"/>
  <!-- Key to deduplicate nodes by character names -->
  <xsl:key name="nodes" match="interaction/@from | interaction/@to" use="."/>
  <xsl:template match="/interactions">
    {
      "nodes": [
        <!-- Generate unique nodes -->
        <xsl:for-each select="//interaction/@from | //interaction/@to">
          <xsl:sort select="."/>
          <xsl:if test="generate-id(.) = generate-id(key('nodes', .)[1])">
            {"id": "<xsl:value-of select="."/>"}
            <xsl:if test="position() != last()">,</xsl:if>
          </xsl:if>
        </xsl:for-each>
      ],
      "edges": [
        <!-- Generate edges -->
        <xsl:for-each select="interaction">
          {"from": "<xsl:value-of select="@from"/>", "to": "<xsl:value-of select="@to"/>", "scene": <xsl:value-of select="@scene"/>}
          <xsl:if test="position() != last()">,</xsl:if>
        </xsl:for-each>
      ]
    }
  </xsl:template>
</xsl:stylesheet>