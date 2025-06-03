package com.en.edu.model.dto;

import lombok.Data;


@Data
public class SectionListDto {

    private Integer id;

    private String sectionName;

    private Integer orderNumber;

    public SectionListDto(Integer id, String sectionName, Integer orderNumber) {
        this.id = id;
        this.sectionName = sectionName;
        this.orderNumber = orderNumber;
    }
}
